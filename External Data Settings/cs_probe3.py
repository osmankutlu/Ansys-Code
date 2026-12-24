# cs_probe3.py  -  run in Ansys Mechanical (2024 R2) from the script console / Automation tab.
# Finds the first Imported Load itself (no need to select anything) and reports how the
# "Coordinate System" Details row can be read and written. The load is restored at the end.
# Report: window + clipboard + %TEMP%\cs_probe3_report.txt
import clr
clr.AddReference("System.Windows.Forms")
clr.AddReference("System.Drawing")
import System
from System.Windows.Forms import Form, TextBox, DockStyle, ScrollBars, Clipboard
from System.Drawing import Size, Font
import os

out = []


def P(s=""):
    out.append(s if isinstance(s, basestring) else str(s))


def S(v):
    try:
        return unicode(v)
    except:
        try:
            return str(v)
        except:
            return "?"


def find_loads(obj, res):
    try:
        kids = list(obj.Children)
    except:
        kids = []
    for k in kids:
        try:
            tname = k.GetType().Name
        except:
            tname = ""
        if "Imported" in tname and tname != "ImportedLoadGroup":
            try:
                k.GetTableByName("Tabular Data")
                res.append(k)
            except:
                pass
        if tname not in ("Geometry", "Mesh", "Connections", "CoordinateSystems", "NamedSelections", "Solution"):
            find_loads(k, res)


loads = []
find_loads(ExtAPI.DataModel.Project.Model, loads)
P("Ansys version: %s" % S(ExtAPI.DataModel.Project.ProductVersion) if hasattr(ExtAPI.DataModel.Project, "ProductVersion") else "Ansys version: ?")
P("imported loads: %s" % ", ".join([S(o.Name) for o in loads]))
ld = None
for o in loads:
    if "emperature" not in S(o.GetType().Name):
        ld = o
        break
if ld is None:
    P("No Imported Load with a coordinate system found.")
else:
    P("Using: %s | %s | id %s" % (S(ld.Name), S(ld.GetType().Name), S(ld.ObjectId)))
    cs_objs = list(ExtAPI.DataModel.Project.Model.CoordinateSystems.Children)
    P("model coordinate systems: %s" % ", ".join(["%s(%s)" % (S(c.Name), S(c.ObjectId)) for c in cs_objs]))
    glob = cs_objs[0]
    other = cs_objs[-1]

    P("")
    P("== 1. getattr on candidate names (works even if dir() does not list them) ==")
    cands = ["TargetCoordinateSystem", "PROPID_TargetCoordinateSystem", "CoordinateSystem",
             "CoordinateSystemSelection", "UVTargetCoordinateSystem", "TargetCoordinateSystemId",
             "RigidTransformTargetCoordinateSystemId", "Coordinate_System", "PROPID_CoordinateSystem"]
    for nm in cands:
        try:
            v = getattr(ld, nm)
            P("  %-42s OK  -> %s" % (nm, S(v)[:90]))
        except Exception as e:
            P("  %-42s --  %s" % (nm, S(e)[:70].replace("\n", " ")))

    P("")
    P("== 2. .NET public properties of the load object containing Coordinate/Projection ==")
    try:
        for pi in ld.GetType().GetProperties():
            if "oordinate" in pi.Name or "rojection" in pi.Name:
                P("  %s : %s  (canwrite=%s)" % (pi.Name, pi.PropertyType.Name, pi.CanWrite))
    except Exception as e:
        P("  reflection failed: %s" % S(e)[:100])

    P("")
    P("== 3. the Details rows whose NAME or CAPTION has 'Coordinate System' ==")
    rows = []
    try:
        for p in list(ld.Properties):
            nm = S(getattr(p, "Name", ""))
            cp = S(getattr(p, "Caption", ""))
            if "oordinate" in nm or "oordinate" in cp:
                rows.append(p)
                vis = ""
                try:
                    vis = "Visible=%s ReadOnly=%s" % (p.Visible, p.ReadOnly)
                except:
                    pass
                P("  Name=%s | Caption=%s | %s" % (nm, cp, vis))
    except Exception as e:
        P("  ld.Properties failed: %s" % S(e)[:100])

    P("")
    P("== 4. members of the Property object of row PROPID_TargetCoordinateSystem ==")
    row = None
    for p in rows:
        if S(getattr(p, "Name", "")) == "PROPID_TargetCoordinateSystem":
            row = p
    if row is None:
        P("  row not found")
    else:
        for m in dir(row):
            if m.startswith("_"):
                continue
            try:
                v = getattr(row, m)
                if callable(v):
                    P("  %-30s (method)" % m)
                else:
                    P("  %-30s = %s" % (m, S(v)[:90]))
            except Exception as e:
                P("  %-30s ERROR %s" % (m, S(e)[:60].replace("\n", " ")))

    P("")
    P("== 5. write tests with the cylindrical/other CS (restored afterwards) ==")

    def attempt(label, getter, setter, value):
        try:
            orig = getter()
        except Exception as e:
            P("  [%s] cannot read: %s" % (label, S(e)[:90].replace("\n", " ")))
            return
        P("  [%s] original = %s" % (label, S(orig)[:80]))
        try:
            setter(value)
            try:
                back = getter()
            except Exception as e2:
                back = "read-back error " + S(e2)[:60]
            P("  [%s] set -> OK, now reads %s" % (label, S(back)[:80]))
        except Exception as e:
            P("  [%s] set -> FAILED: %s" % (label, S(e)[:110].replace("\n", " ")))
        try:
            setter(orig)
            P("  [%s] restored -> %s" % (label, S(getter())[:80]))
        except Exception as e:
            P("  [%s] could not restore: %s" % (label, S(e)[:90].replace("\n", " ")))

    for nm in ("TargetCoordinateSystem", "PROPID_TargetCoordinateSystem"):
        attempt("attr " + nm, lambda nm=nm: getattr(ld, nm), lambda v, nm=nm: setattr(ld, nm, v), other)
    if row is not None:
        for m in ("Value", "InternalValue", "ObjectValue", "SelectedValue", "SelectedObject"):
            if hasattr(row, m):
                attempt("row." + m, lambda m=m: getattr(row, m), lambda v, m=m: setattr(row, m, v), other)

text = "\r\n".join(out)
try:
    f = open(os.path.join(os.environ.get("TEMP", "."), "cs_probe3_report.txt"), "w")
    f.write(text.encode("utf-8"))
    f.close()
except:
    pass
try:
    Clipboard.SetText(text)
except:
    pass
form = Form()
form.Text = "cs_probe3 report (also copied to the clipboard)"
form.Size = Size(1100, 700)
tb = TextBox()
tb.Multiline = True
tb.ReadOnly = True
tb.ScrollBars = ScrollBars.Both
tb.WordWrap = False
tb.Dock = DockStyle.Fill
tb.Font = Font("Consolas", 9)
tb.Text = text
form.Controls.Add(tb)
form.Show()
