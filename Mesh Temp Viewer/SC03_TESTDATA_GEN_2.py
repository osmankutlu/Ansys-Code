# -*- coding: utf-8 -*-
# SC03_TESTDATA_GEN_2 : SC03 CONVERTER icin buyuk test verisi uretici (mesh / temp / disp / prt)
# Ansys Mechanical (IronPython 2.7) icinde calistir. Veriyi C# ile hizli yazar (~50-100 MB/s).
import clr
clr.AddReference("System")
clr.AddReference("System.Core")
clr.AddReference("System.Windows.Forms")
clr.AddReference("System.Drawing")
import System
from System import Environment
from System.IO import Path, DriveInfo, Directory
from System.Drawing import Size, Point, Font, FontStyle
from System.Windows.Forms import (Form, Label, TextBox, Button, ProgressBar, Timer, ComboBox,
    ComboBoxStyle, MessageBox, MessageBoxButtons, MessageBoxIcon, FormBorderStyle, FormStartPosition)
from Microsoft.CSharp import CSharpCodeProvider
from System.CodeDom.Compiler import CompilerParameters

SRC = r'''
using System;
using System.IO;
using System.Text;
using System.Threading;
using System.Globalization;

namespace SC3G
{
    public static class Gen
    {
        public static volatile int ProgressPm;      // 0..1000
        public static volatile bool Cancel;
        public static volatile string Status = "";
        public static volatile string Error = "";
        public static volatile bool Done;
        public static long BytesMesh, BytesTemp, BytesDisp, BytesPrt;
        public static int Steps, NodeCount, ElemCount;
        public static long MaxNodeId;

        static readonly CultureInfo IC = CultureInfo.InvariantCulture;
        static long tempDone, dispDone, tempTotal, dispTotal;
        static readonly int[] XC = { 0, 45, 80, 170, 235, 330 };
        static readonly int[] YC = { 0, 70, 150, 230, 300 };
        static readonly int[] DomOrder = { 14, 3, 17, 9, 1, 20, 6, 12, 2, 19, 8, 16, 5, 11, 4, 18, 10, 15, 7, 13 };

        static uint Hash(uint x)
        {
            x ^= x >> 16; x *= 0x7feb352d; x ^= x >> 15; x *= 0x846ca68b; x ^= x >> 16; return x;
        }

        // Node ids: strictly increasing, gaps, last id close to idMax.
        public static long[] MakeIds(int nn, long idMax)
        {
            long[] ids = new long[nn];
            long S = Math.Max(1L, (idMax - 1) / Math.Max(1, nn));
            for (int k = 0; k < nn; k++)
                ids[k] = 1 + (long)k * S + (S > 1 ? (long)(Hash((uint)k * 2654435761u + 12345u) % (uint)S) : 0L);
            return ids;
        }

        static int BlockDom(int ix, int iy, int nx, int ny)
        {
            int fx = (int)((long)ix * 330 / nx), fy = (int)((long)iy * 300 / ny);
            int i = 0, j = 0;
            for (int a = 0; a < 5; a++) if (XC[a] <= fx) i = a;
            for (int a = 0; a < 4; a++) if (YC[a] <= fy) j = a;
            return DomOrder[j * 5 + i];
        }

        public static void Start(string dir, string name, double totalGB, int nodesTarget, long idMax, int digits, double noise)
        {
            Done = false; Cancel = false; Error = ""; ProgressPm = 0; Status = "start";
            Thread t = new Thread(delegate() { Run(dir, name, totalGB, nodesTarget, idMax, digits, noise); });
            t.IsBackground = true; t.Start();
        }

        public static void Run(string dir, string name, double totalGB, int nodesTarget, long idMax, int digits, double noise)
        {
            Cancel = false; Done = false; Error = ""; ProgressPm = 0; tempDone = dispDone = 0;
            try
            {
                if (digits < 3) digits = 3; if (digits > 15) digits = 15;
                Directory.CreateDirectory(dir);
                int ny = (int)Math.Sqrt(nodesTarget / 1.1); if (ny < 10) ny = 10;
                int nx = (int)((long)nodesTarget / (ny + 1)) - 1; if (nx < 10) nx = 10;
                int nn = (nx + 1) * (ny + 1), ne = nx * ny;
                NodeCount = nn; ElemCount = ne;
                long[] ids = MakeIds(nn, idMax);
                MaxNodeId = ids[nn - 1];

                Status = "mesh";
                WriteMesh(Path.Combine(dir, name + ".mesh"), nx, ny, ids);
                WritePrt(Path.Combine(dir, name + ".prt"));
                if (Cancel) { Status = "cancelled"; Done = true; return; }

                // spatial shapes
                double[] a = new double[nn], b = new double[nn], u = new double[nn], v = new double[nn];
                for (int iy = 0; iy <= ny; iy++)
                    for (int ix = 0; ix <= nx; ix++)
                    {
                        int k = iy * (nx + 1) + ix; double x = ix / (double)nx, y = iy / (double)ny;
                        a[k] = 450 * Math.Exp(-3 * x) * (0.6 + 0.4 * Math.Cos(3 * y));
                        b[k] = 80 * Math.Sin(6 * x) * Math.Sin(5 * y);
                        u[k] = 0.0178 + 0.004 * x + 0.002 * Math.Sin(4 * y) + 0.0008 * x * y;
                        v[k] = -0.0115 + 0.006 * y - 0.003 * x * x + 0.0005 * Math.Cos(7 * x);
                    }
                // size of one block (measure real row widths)
                string tr = TempRow(ids[nn - 1], 300.123456789, digits);
                string dr = DispRow(ids[nn - 1], 0.0178912345678, -0.0115341234567, digits);
                long perStep = (long)nn * (tr.Length + 2) + (long)nn * (dr.Length + 2) + 200;
                int steps = (int)Math.Max(1, Math.Round(totalGB * 1e9 / perStep));
                Steps = steps;
                tempTotal = (long)steps * nn; dispTotal = tempTotal;

                string tpath = Path.Combine(dir, name + ".temp"), dpath = Path.Combine(dir, name + ".disp");
                Status = "fields";
                Thread tt = new Thread(delegate() { try { WriteTemp(tpath, ids, a, b, steps, digits, noise); } catch (Exception e) { Error = "temp: " + e.Message; Cancel = true; } });
                Thread td = new Thread(delegate() { try { WriteDisp(dpath, ids, u, v, steps, digits, noise); } catch (Exception e) { Error = "disp: " + e.Message; Cancel = true; } });
                tt.Start(); td.Start();
                while (tt.IsAlive || td.IsAlive)
                {
                    Thread.Sleep(150);
                    double tot = tempTotal + dispTotal;
                    ProgressPm = (int)Math.Min(1000, 1000.0 * (Interlocked.Read(ref tempDone) + Interlocked.Read(ref dispDone)) / tot);
                }
                BytesMesh = new FileInfo(Path.Combine(dir, name + ".mesh")).Length;
                BytesPrt = new FileInfo(Path.Combine(dir, name + ".prt")).Length;
                BytesTemp = File.Exists(tpath) ? new FileInfo(tpath).Length : 0;
                BytesDisp = File.Exists(dpath) ? new FileInfo(dpath).Length : 0;
                Status = Cancel ? (Error.Length > 0 ? "error" : "cancelled") : "ok";
                if (!Cancel) ProgressPm = 1000;
            }
            catch (Exception e) { Error = e.Message; Status = "error"; }
            Done = true;
        }

        static string Pad(string s, int w) { return s.Length >= w ? s : new string(' ', w - s.Length) + s; }

        public static string G(double v, int digits)
        {
            if (v == 0) return "0";
            string s = v.ToString("G" + digits, IC);
            int e = s.IndexOf('E');
            if (e > 0)
            {   // C style exponent: E+05 -> e+05
                string m = s.Substring(0, e); string ex = s.Substring(e + 1);
                char sg = ex[0] == '-' ? '-' : '+'; ex = ex.TrimStart('+', '-');
                if (ex.Length < 2) ex = "0" + ex;
                return m + "e" + sg + ex;
            }
            return s;
        }

        static string E(double v, int dec)
        {
            return v.ToString("0." + new string('0', dec) + "E+00", IC);
        }

        public static string TempRow(long id, double t, int digits)
        {
            return Pad(id.ToString(IC), 18) + " " + Pad(G(t, digits), 12);
        }

        public static string DispRow(long id, double ux, double uy, int digits)
        {
            string sx = Pad(G(ux, digits), 10);
            string sy = Pad(E(uy, Math.Max(1, digits - 1)), 12);
            return Pad(id.ToString(IC), 18) + " " + sx + " " + sy + "  0.0000     0.0d0 0.0d0 0.0d0";
        }

        static void WriteMesh(string path, int nx, int ny, long[] ids)
        {
            int nn = (nx + 1) * (ny + 1), ne = nx * ny;
            using (StreamWriter w = new StreamWriter(path, false, new UTF8Encoding(false), 1 << 20))
            {
                w.NewLine = "\r\n";
                w.WriteLine("25 0 0 1 0 0 0 0 0");
                w.WriteLine("No job title is available");
                w.WriteLine("26 0 0 1 " + nn + " " + ne + " 0 0");
                w.WriteLine(" 2.0A");
                double sx = 66.0 / nx, sy = 60.0 / ny;
                for (int iy = 0; iy <= ny; iy++)
                    for (int ix = 0; ix <= nx; ix++)
                    {
                        int k = iy * (nx + 1) + ix;
                        w.WriteLine(" 1 " + ids[k] + " 0 2 0 0 0 0 0");
                        w.WriteLine(" " + E(40.0 + ix * sx, 9) + " " + E(-30.0 + iy * sy, 9) + " 0.000000000E+00");
                        w.WriteLine(" 1G 6 0 0 000000");
                    }
                int e = 0;
                for (int iy = 0; iy < ny; iy++)
                    for (int ix = 0; ix < nx; ix++)
                    {
                        e++;
                        int k0 = iy * (nx + 1) + ix, k1 = k0 + 1, k2 = k1 + nx + 1, k3 = k0 + nx + 1;
                        w.WriteLine(" 2 " + e + " 3 " + BlockDom(ix, iy, nx, ny) + " 0 0 0 0 0");
                        w.WriteLine(" 4 3 3 0 0.0E+00 0.0E+00 0.0E+00");
                        w.WriteLine(" " + ids[k0] + " " + ids[k1] + " " + ids[k2] + " " + ids[k3]);
                    }
            }
        }

        static void WritePrt(string path)
        {
            string[] mats = { "INC718A", "INC718B", "M50", "Hastelloy_X", "Ti64", "##DUMMY" };
            string[] kin = { "Plane stress axisymmetric", "Axisymmetric" };
            string[] names = { "DISK_BORE", "DISK_WEB", "DISK_RIM", "SEAL_FRONT", "SEAL_REAR", "SHAFT_A", "SHAFT_B", "BEARING", "SPACER", "BLADE_ROOT" };
            int[] comp = { 5, 5, 1, 8, 8, 9, 2, 2, 2, 3, 3, 4, 6, 6, 7, 7, 10, 10, 11, 12 };
            StringBuilder sb = new StringBuilder();
            sb.Append("ANALYSIS SUMMARY\r\n  DOMAINS\r\n  -------\r\n\r\n  Domain  Component  Material     Kinematics                    Name\r\n\r\n");
            for (int d = 1; d <= 20; d++)
            {
                int c = comp[d - 1];
                string nm = (d % 4 != 0) ? "D" + d + "_" + (d % 3 + 1) : names[(d / 4) % names.Length] + "_" + d;
                sb.Append(d.ToString().PadLeft(6) + " " + c.ToString().PadLeft(7) + "      " + mats[c % mats.Length].PadRight(12) + " " + kin[d % 2].PadRight(28) + " " + nm + "\r\n");
            }
            sb.Append("\r\nDOMAIN THICKNESSES AND SPEEDS\r\n");
            for (int d = 1; d <= 20; d++) sb.Append(d.ToString().PadLeft(6) + "   5.53*12\r\n");
            sb.Append("\r\nMASS PROPERTIES\r\n\r\n");
            File.WriteAllText(path, sb.ToString(), new UTF8Encoding(false));
        }

        static double StepTime(int s) { return s * 30.0 + (s * s) * 0.01; }
        static double StepRpm(int s) { return 1000.0 * (1 + s % 7); }
        static double Fr(int s, int steps) { return steps <= 1 ? 1.0 : s / (double)(steps - 1); }

        static void WriteTemp(string path, long[] ids, double[] a, double[] b, int steps, int digits, double noise)
        {
            int nn = ids.Length;
            using (StreamWriter w = new StreamWriter(path, false, new UTF8Encoding(false), 1 << 22))
            {
                w.NewLine = "\r\n"; uint seed = 777;
                for (int s = 0; s < steps; s++)
                {
                    if (Cancel) return;
                    double f = Fr(s, steps), g = f, h = f * (1 + 0.2 * Math.Sin(s * 0.3));
                    w.WriteLine("TEMPERATURES"); w.WriteLine("CASE=" + (s + 1).ToString(IC).PadLeft(6));
                    w.WriteLine("NODE= " + nn); w.WriteLine("TIME=" + StepTime(s).ToString("F4", IC).PadLeft(10));
                    w.WriteLine("RPM =" + StepRpm(s).ToString("F5", IC).PadLeft(10)); w.WriteLine("NODE TEMPERATURE (DEGREES C)");
                    for (int k = 0; k < nn; k++)
                    {
                        seed = Hash(seed + 0x9e3779b9u);
                        double r = ((seed & 0xFFFFFF) / 16777216.0 - 0.5) * 2.0 * noise;
                        double t = 300 + g * a[k] + h * b[k]; t += t * r * 0.01;
                        w.WriteLine(TempRow(ids[k], t, digits));
                    }
                    Interlocked.Add(ref tempDone, nn);
                }
            }
        }

        static void WriteDisp(string path, long[] ids, double[] u, double[] v, int steps, int digits, double noise)
        {
            int nn = ids.Length;
            using (StreamWriter w = new StreamWriter(path, false, new UTF8Encoding(false), 1 << 22))
            {
                w.NewLine = "\r\n"; uint seed = 4242;
                for (int s = 0; s < steps; s++)
                {
                    if (Cancel) return;
                    double f = Fr(s, steps);
                    double gs = 0.2 + 0.8 * f * (1 + 0.1 * Math.Cos(s * 0.17));
                    w.WriteLine("DEFLECTIONS"); w.WriteLine("CASE=" + (s + 1).ToString(IC).PadLeft(6));
                    w.WriteLine("NODE= " + nn.ToString(IC).PadLeft(10)); w.WriteLine("TIME=" + StepTime(s).ToString("F5", IC).PadLeft(10));
                    w.WriteLine("RPM =" + StepRpm(s).ToString("F5", IC).PadLeft(10)); w.WriteLine("NODE UX UY UZ TX TY TZ");
                    for (int k = 0; k < nn; k++)
                    {
                        seed = Hash(seed + 0x9e3779b9u);
                        double r = ((seed & 0xFFFFFF) / 16777216.0 - 0.5) * 2.0 * noise;
                        double ux = u[k] * gs, uy = v[k] * gs; ux += ux * r * 0.01; uy += uy * r * 0.01;
                        w.WriteLine(DispRow(ids[k], ux, uy, digits));
                    }
                    Interlocked.Add(ref dispDone, nn);
                }
            }
        }
    }
    public class Ctl
    {
        public void Start(string dir, string name, double gb) { Gen.Start(dir, name, gb, 300000, 5000000L, 6, 0.1); }
        public void DoCancel() { Gen.Cancel = true; }
        public int ProgressPm { get { return Gen.ProgressPm; } }
        public string Status { get { return Gen.Status; } }
        public string Error { get { return Gen.Error; } }
        public bool Done { get { return Gen.Done; } }
        public int NodeCount { get { return Gen.NodeCount; } }
        public int ElemCount { get { return Gen.ElemCount; } }
        public int Steps { get { return Gen.Steps; } }
        public long MaxNodeId { get { return Gen.MaxNodeId; } }
        public long BytesMesh { get { return Gen.BytesMesh; } }
        public long BytesTemp { get { return Gen.BytesTemp; } }
        public long BytesDisp { get { return Gen.BytesDisp; } }
        public long BytesPrt { get { return Gen.BytesPrt; } }
    }
}
'''

def compile_gen():
    p = CompilerParameters()
    p.GenerateInMemory = True
    p.ReferencedAssemblies.Add("System.dll")
    p.ReferencedAssemblies.Add("System.Core.dll")
    p.CompilerOptions = "/optimize+"
    r = CSharpCodeProvider().CompileAssemblyFromSource(p, SRC)
    if r.Errors.HasErrors:
        msg = "\n".join([str(e) for e in r.Errors])
        raise Exception("C# derleme hatasi:\n" + msg)
    return r.CompiledAssembly.GetType("SC3G.Ctl")


class GenForm(Form):
    def __init__(self):
        Form.__init__(self)
        self.Text = "SC03 test verisi uretici"
        self.Size = Size(560, 330)
        self.FormBorderStyle = FormBorderStyle.FixedDialog
        self.MaximizeBox = False
        self.StartPosition = FormStartPosition.CenterScreen
        self.G = None
        self.rows = {}
        defaults = [
            ("folder", "Klasor", Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments), "sc3_testdata")),
            ("name", "Dosya adi (uzantisiz)", "big_test"),
            ("gb", "Toplam boyut (GB, temp+disp)", "5"),
        ]
        y = 14
        for key, lab, val in defaults:
            l = Label(); l.Text = lab; l.Location = Point(14, y + 3); l.Size = Size(250, 20); self.Controls.Add(l)
            t = TextBox(); t.Text = val; t.Location = Point(270, y); t.Size = Size(260, 22); self.Controls.Add(t)
            self.rows[key] = t
            y += 32
        self.info = Label(); self.info.Location = Point(14, y + 2); self.info.Size = Size(520, 62)
        self.Controls.Add(self.info)
        y += 66
        self.bar = ProgressBar(); self.bar.Location = Point(14, y); self.bar.Size = Size(516, 22); self.bar.Minimum = 0; self.bar.Maximum = 1000
        self.Controls.Add(self.bar)
        y += 30
        self.stat = Label(); self.stat.Location = Point(14, y); self.stat.Size = Size(516, 40); self.Controls.Add(self.stat)
        y += 44
        self.bgo = Button(); self.bgo.Text = "Uret"; self.bgo.Location = Point(300, y); self.bgo.Size = Size(110, 30)
        self.bgo.Click += self.on_go; self.Controls.Add(self.bgo)
        self.bcn = Button(); self.bcn.Text = "Iptal"; self.bcn.Location = Point(420, y); self.bcn.Size = Size(110, 30)
        self.bcn.Click += self.on_cancel; self.bcn.Enabled = False; self.Controls.Add(self.bcn)
        self.tm = Timer(); self.tm.Interval = 300; self.tm.Tick += self.on_tick
        self.rows["gb"].TextChanged += self.upd_info
        self.rows["folder"].TextChanged += self.upd_info
        self.upd_info(None, None)

    def vals(self):
        r = self.rows
        return (r["folder"].Text.strip(), r["name"].Text.strip(), float(r["gb"].Text.replace(",", ".")))

    def upd_info(self, s, e):
        try:
            folder, name, gb = self.vals()
            free = ""
            try:
                root = Path.GetPathRoot(Path.GetFullPath(folder))
                free = "   Bos disk (%s): %.1f GB" % (root, DriveInfo(root).AvailableFreeSpace / 1e9)
            except Exception:
                pass
            self.info.Text = ("Yaklasik cikti: %.2f GB + mesh ~60 MB%s\n~300 000 node, node numaralari 5 000 000'e kadar (araliklu), 6 hane." % (gb, free))
        except Exception:
            self.info.Text = "Degerleri kontrol et."

    def on_go(self, s, e):
        try:
            folder, name, gb = self.vals()
        except Exception:
            MessageBox.Show("Sayisal alanlari kontrol et.", "Hata"); return
        if gb <= 0:
            MessageBox.Show("Boyut 0dan buyuk olmali.", "Hata"); return
        try:
            root = Path.GetPathRoot(Path.GetFullPath(folder))
            free = DriveInfo(root).AvailableFreeSpace / 1e9
            if free < gb * 1.05 + 0.5:
                MessageBox.Show("Diskte yer yetmiyor: gerekli ~%.1f GB, bos %.1f GB." % (gb * 1.05 + 0.5, free), "Disk", MessageBoxButtons.OK, MessageBoxIcon.Warning)
                return
        except Exception:
            pass
        try:
            if self.G is None:
                self.stat.Text = "C# derleniyor..."; self.Refresh()
                self.G = System.Activator.CreateInstance(compile_gen())
            self.G.Start(folder, name, gb)
        except Exception as ex:
            MessageBox.Show(str(ex), "Hata"); return
        self.bgo.Enabled = False; self.bcn.Enabled = True; self.tm.Start()
        self.t0 = System.DateTime.Now

    def on_cancel(self, s, e):
        if self.G is not None:
            self.G.DoCancel()

    def on_tick(self, s, e):
        G = self.G
        pm = int(G.ProgressPm)
        self.bar.Value = max(0, min(1000, pm))
        el = (System.DateTime.Now - self.t0).TotalSeconds
        st = str(G.Status)
        txt = "%s  %%%.1f   gecen %d sn" % (st, pm / 10.0, el)
        if pm > 20 and st == "fields":
            txt += "   kalan ~%d sn" % (el * (1000 - pm) / pm)
        self.stat.Text = txt
        if G.Done:
            self.tm.Stop(); self.bgo.Enabled = True; self.bcn.Enabled = False
            if str(G.Error):
                self.stat.Text = "HATA: " + str(G.Error)
            elif str(G.Status) == "ok":
                self.stat.Text = ("BITTI. node=%d  eleman=%d  adim=%d  en buyuk node no=%d\nmesh %.1f MB  temp %.2f GB  disp %.2f GB  prt %.1f KB   (%d sn)"
                    % (G.NodeCount, G.ElemCount, G.Steps, G.MaxNodeId, G.BytesMesh / 1e6, G.BytesTemp / 1e9, G.BytesDisp / 1e9, G.BytesPrt / 1e3, el))
            else:
                self.stat.Text = "Iptal edildi (dosyalar yarim kalmis olabilir, sil)."


f = GenForm()
f.ShowDialog()
