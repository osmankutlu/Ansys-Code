# -*- coding: utf-8 -*-
# v31: no big Python sets (set() of 215k ids cost ~8 s twice), no strain-operator probing; sorted id lists everywhere.
# v30: DPF operators get the already loaded mesh (no per-call mesh reload), NS fast path first, lighter contour redraw, GC/NS diagnostics.
# v29: fast NS (UI id == RST id verified on a sample of nodes), strain-operator detection on a few probe nodes.
# ============================================================
# Strain-Life Tool - ANSYS Mechanical (IronPython 2.7)
# v6: per-node cycle from an RST file + contour on the model
#
# Flow (wizard windows):
#   1) Walker window     : Serie + any number of Temperature / Walker pairs (Add / Remove)
#   2) Data window(s)    : one per temperature -> R ratio + pasted Total Strain / Cycle
#   3) Run window        : Analysis, RST file, Named Selection, cycle upper limit
#   Then (Named Selection -> nodes, same resolver as the Cut BC tool):
#     * Equivalent Total Strain per node over the LOAD STEPS (time 0 excluded,
#       last set of every load step, no substeps)  -> max strain (B5) / min strain (B6)
#     * max temperature per node (structural BFE temperature in the RST)
#     * for EVERY given temperature: node cycle with that temperature's Walker,
#       R ratio and power fit  (B3,B7,B10,B11,B12 -> Cycle = A*|B12|^aaa)
#     * node cycle = LINEAR interpolation (or extrapolation with the nearest two)
#       between those cycles at the node's max temperature
#     * infinite life (B12 = 0 / result above the limit) -> upper limit (editable)
#     * result is the cycle value itself (not log) and is shown on the model as a
#       DPF Python Result (same mechanism as the averaging error tool)
#   Results window shows the fit summary + node table; "Export to Excel" is optional.
#
# Strain operator in DPF: found by probing a list of candidates (see log).
# ============================================================

import os
import time
import threading
import math
import math as _math
import clr
clr.AddReference("System.Windows.Forms")
clr.AddReference("System.Drawing")

from System.Windows.Forms import (
    Form, Button, Label, TextBox, ScrollBars, ComboBox, ComboBoxStyle,
    ListView, ListViewItem, View, ColumnHeader, OpenFileDialog,
    CheckedListBox, Screen,
    DataGridView, DataGridViewTextBoxColumn, DataGridViewAutoSizeColumnsMode,
    DialogResult, FormStartPosition, MessageBox, MessageBoxButtons,
    MessageBoxIcon, FormBorderStyle, Cursor, Cursors, Application, AnchorStyles
)
from System.Drawing import Size, Point, Color, Font, FontStyle
from System import Int32
from System.Collections.Generic import List as _NetList

try:
    import mech_dpf
    import Ans.DataProcessing as dpf
except Exception:          # allows the pure logic to be tested outside Mechanical
    mech_dpf = None
    dpf = None

# =====================================================================
# STYLE CONSTANTS  (same look as the other tools)
# =====================================================================
LBL_H     = 20
CTRL_FONT = Font("Segoe UI", 9)
HDR_FONT  = Font("Segoe UI", 9, FontStyle.Bold)
BTN_BLUE  = Color.FromArgb(0, 120, 215)
BTN_RED   = Color.FromArgb(180, 30, 30)

BLOCK_STRIDE = 18      # columns between dataset blocks on the sheet
DATA_ROW0    = 10      # first data row of the Total Strain / Cycle table
SHEET_NAME   = "Strain Life"
NODE_SHEET   = "Node Results"
DEFAULT_CAP  = 1e10
GRID_MIN_ROWS = 14
MAX_TABLE_ROWS = 2000  # rows shown in the results window (lowest cycle first; Excel gets all)


def _blue_btn(text, w, h):
    b = Button()
    b.Text = text; b.Size = Size(w, h)
    b.Font = HDR_FONT; b.BackColor = BTN_BLUE
    b.ForeColor = Color.White; b.FlatStyle = 0
    return b

def _grey_btn(text, w, h):
    b = Button()
    b.Text = text; b.Size = Size(w, h); b.Font = CTRL_FONT
    return b

def _red_btn(text, w, h):
    b = Button()
    b.Text = text; b.Size = Size(w, h)
    b.Font = CTRL_FONT; b.BackColor = BTN_RED
    b.ForeColor = Color.White; b.FlatStyle = 0
    return b

def _lbl(text, x, y, w, bold=True):
    l = Label()
    l.Text = text; l.Location = Point(x, y); l.Size = Size(w, LBL_H)
    l.Font = HDR_FONT if bold else CTRL_FONT
    return l



# =====================================================================
# PURE HELPERS  (no GUI / no Excel)
# =====================================================================
def to_float(s):
    """Parse '0,0123' / '1.5' / '1,234.5' / '1.234,5' -> float."""
    s = str(s).strip().replace(" ", "")
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):      # 1.234,5 (european)
            s = s.replace(".", "").replace(",", ".")
        else:                                 # 1,234.5
            s = s.replace(",", "")
    else:
        s = s.replace(",", ".")
    return float(s)


def parse_pairs(text):
    """Parse pasted text (Excel copy: tab separated) into [(x, y), ...].
    Lines that are not two numbers (headers etc.) are skipped.
    Returns (rows, skipped_line_numbers)."""
    rows = []; skipped = []
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        if "\t" in line:
            parts = line.split("\t")
        else:
            parts = line.replace(";", " ").split()
        parts = [p.strip() for p in parts if p.strip() != ""]
        if len(parts) < 2:
            skipped.append(i + 1); continue
        try:
            x = to_float(parts[0]); y = to_float(parts[1])
        except Exception:
            skipped.append(i + 1); continue
        rows.append((x, y))
    return rows, skipped


def power_fit(xs, ys):
    """Least squares on ln(y) vs ln(x)  ==  Excel power trendline.
    y = A * x^b.  Returns (A, b, r2)."""
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    n = len(lx)
    mx = sum(lx) / n
    my = sum(ly) / n
    sxx = sum((a - mx) ** 2 for a in lx)
    sxy = sum((a - mx) * (c - my) for a, c in zip(lx, ly))
    syy = sum((c - my) ** 2 for c in ly)
    b = sxy / sxx
    A = math.exp(my - b * mx)
    r2 = (sxy * sxy) / (sxx * syy) if syy > 0 else 1.0
    return A, b, r2


def col_letter(n):
    s = ""
    while n > 0:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def rgb(r, g, b):
    return r + g * 256 + b * 65536


def trim_num(v, decimals=15):
    """Fixed notation with up to `decimals` decimals, no trailing zeros."""
    s = ("%." + str(decimals) + "f") % v
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    if s in ("", "-0"):
        s = "0"
    return s


def num_fmt_auto(v):
    """Excel number format without trailing zeros ('0' for whole numbers)."""
    try:
        if abs(v - round(v)) < 1e-12:
            return "0"
    except Exception:
        pass
    return "0.###############"


def num_or_text(s):
    try:
        return to_float(s)
    except Exception:
        return str(s)


def calc_block(ds, A, b):
    """Python mirror of the sheet formulas (used for the summary and tests).
    Returns dict with B3,B7,B8,B10,B11,B12,B13 (None if undefined)."""
    B1 = ds.walker; B2 = ds.r_ratio; B5 = ds.max_strain; B6 = ds.min_strain
    out = {}
    try:
        B3 = B6 / B5
        B7 = (B5 - B6) / 2.0
        B8 = B5 - B6
        out["B3"] = B3; out["B7"] = B7; out["B8"] = B8
        B10 = ((B7 * (2.0 / (1.0 - B3))) * ((1.0 - B3) ** B1)) / ((1.0 - B2) ** B1)
        B11 = B2 * B10
        B12 = B10 - B11
        B13 = A * (abs(B12) ** b)
        out["B10"] = B10; out["B11"] = B11; out["B12"] = B12; out["B13"] = B13
    except Exception:
        pass
    return out


class DataSet(object):
    def __init__(self, temp, serie, r_ratio, walker, max_strain, min_strain, rows):
        self.temp = temp
        self.serie = serie
        self.r_ratio = r_ratio          # -> B2 (Available R Ratio, test)
        self.walker = walker            # -> B1
        self.max_strain = max_strain    # -> B5
        self.min_strain = min_strain    # -> B6
        self.rows = rows                # [(total_strain, cycle), ...]

    def label(self):
        return "T={0} | {1} | R={2:g}".format(self.temp, self.serie, self.r_ratio)


# =====================================================================
# EXCEL BUILDER  (COM)
# =====================================================================


# =====================================================================
# RST / DPF BACKEND  (from the Cut BC tool)
# =====================================================================
def contains_non_ascii(name):
    """
    Named Selection isminde ASCII disi karakter (Turkce ı,ğ,ü,ş,ö,ç vb. dahil)
    var mi kontrol eder. .NET string <-> Python str gecislerinde bu karakterler
    "ascii codec can't decode" hatasina yol acabildigi icin, export baslamadan
    once kullaniciya acik bir uyari vermek amaciyla kullanilir.
    """
    if not name:
        return False
    try:
        for ch in name:
            if ord(ch) > 127:
                return True
        return False
    except:
        return True

def safe_str(net_obj):
    """
    .NET String'i Python str'e GUVENLE cevirir.
    Duz str(net_obj) cagrisi, icinde Turkce gibi ASCII-disi karakter olan
    .NET String'lerde IronPython'da "'ascii' codec can't decode byte..." hatasi
    firlatip programi unhandled-exception ekranina dusurebilir.
    Bu fonksiyon ASLA exception firlatmaz; basarisiz olursa, en azindan
    ASCII-disi karakterleri '?' ile degistirilmis bir metin dondurur, boylece
    kod akisi devam edebilir ve contains_non_ascii() ile sorunu tespit edip
    kullaniciya temiz bir uyari gosterebiliriz.
    """
    if net_obj is None:
        return ""
    try:
        return str(net_obj)
    except:
        pass
    try:
        u = unicode(net_obj)
        out = []
        for ch in u:
            out.append(ch if ord(ch) <= 127 else "?")
        return "".join(out)
    except:
        return "<unreadable name>"

def attach_ns_name_warning(combo):
    """
    Combo'da bir Named Selection secildigi anda ismini kontrol eder.
    ASCII-disi (Turkce vb.) karakter icerirse aninda temiz bir Ingilizce
    uyari gosterir ve secimi "-- Select --"'a geri alir, boylece bozuk
    isimli bir NS ile export adimina hic gecilmez.
    """
    def _handler(sender, args):
        try:
            if sender.SelectedIndex <= 0:
                return
            name = safe_str(sender.SelectedItem)
            if contains_non_ascii(name):
                MessageBox.Show(
                    "The Named Selection '{0}' contains non-English characters "
                    "(e.g. Turkish letters). Please rename it in Mechanical using "
                    "only standard English letters/numbers, then select it again.".format(name),
                    "Invalid Named Selection Name",
                    MessageBoxButtons.OK, MessageBoxIcon.Warning)
                sender.SelectedIndex = 0
        except:
            # Bu kontrolun kendisi asla ana akisi bozmamali
            pass
    combo.SelectedIndexChanged += _handler

def _to_net_int_list(py_ids):
    lst = _NetList[Int32]()
    for i in py_ids:
        lst.Add(int(i))
    return lst

# =======================================================================
# DPF BACKEND

def is_thermal_file(path):
    """True for a thermal result file (.rth)."""
    try:
        return os.path.splitext(str(path))[1].lower() == ".rth"
    except:
        return False

_CUR_RST = [""]


def dpf_load(rst_path):
    try:
        _CUR_RST[0] = "{0}|{1}".format(rst_path, os.path.getmtime(rst_path))
    except Exception:
        _CUR_RST[0] = rst_path
    ds = dpf.DataSources(rst_path)
    model = dpf.Model(ds)
    return ds, model

def get_load_step_info(dpf_model):
    """
    RST'deki load step'leri ve her load step'in son result set ID'sini dondurur.
    Donen: [(load_step_no, last_set_id, time_val), ...]

    Substep yoksa: [(1, 1, t1), (2, 2, t2), ...]
    Substep varsa: [(1, 5, t5), (2, 10, t10), ...] -- her load step'in SON set'i
    Bu Mechanical'in davranisiyla eslesir (Step N = load step N'nin son substep'i).
    """
    tf = dpf_model.TimeFreqSupport
    n_sets = int(tf.NumberSets)

    try:
        time_vals = list(tf.TimeFreqs.Data)
    except:
        time_vals = [0.0] * n_sets

    # Yontem 1: StepIds field'i (her setin hangi load step'e ait oldugunu verir)
    step_ids = None
    try:
        sfield = tf.StepIds
        step_ids = [int(x) for x in sfield.Data]
    except:
        pass

    if step_ids and len(step_ids) == n_sets:
        # Load step bazinda grupla; her load step icin SON seti al
        seen = {}
        for i in range(n_sets):
            ls = step_ids[i]
            set_id = i + 1
            t = float(time_vals[i]) if i < len(time_vals) else 0.0
            seen[ls] = (set_id, t)  # ayni load step'te sonraki override eder
        return sorted([(ls, sid, t) for ls, (sid, t) in seen.items()])

    # Yontem 2: NumberSetsPerStep field'i
    try:
        nps = [int(x) for x in tf.NumberSetsPerStep.Data]
        result = []
        cumul = 0
        for ls_idx, count in enumerate(nps):
            cumul += count
            last_sid = cumul
            t = float(time_vals[last_sid - 1]) if last_sid - 1 < len(time_vals) else 0.0
            result.append((ls_idx + 1, last_sid, t))
        return result
    except:
        pass

    # Fallback: her set = ayri load step (substep yok veya okunamadi)
    return [(i + 1, i + 1, float(time_vals[i]) if i < len(time_vals) else 0.0)
            for i in range(n_sets)]

def get_num_sets(dpf_model):
    """Geriye donuk uyumluluk icin."""
    try:
        return int(dpf_model.TimeFreqSupport.NumberSets)
    except:
        return 1

def fc_count(fc):
    try:
        return fc.FieldCount
    except:
        try:
            return len(fc)
        except:
            return 1

def fc_get_field(fc, i):
    try:
        return fc[i]
    except:
        return fc.GetFieldByIndex(i)

# ------------------- MESH + COORDINATES (v2 fallback chain) -----------
def get_mesh(ds, dpf_model, log):
    mesh = None
    try:
        mesh = dpf_model.Mesh
        log.append("Mesh: model.Mesh OK")
    except Exception as e:
        log.append("Mesh: model.Mesh basarisiz -> {0}".format(str(e)))
    if mesh is None:
        try:
            mop = dpf.operators.mesh.mesh_provider()
            mop.inputs.data_sources.Connect(ds)
            mesh = mop.outputs.mesh.GetData()
            log.append("Mesh: mesh_provider OK")
        except Exception as e:
            log.append("Mesh: mesh_provider basarisiz -> {0}".format(str(e)))
    if mesh is None:
        try:
            mop = dpf.Operator("mapdl::rst::MeshProvider")
            mop.Connect(4, ds)  # pin 4 = data_sources
            mesh = mop.GetOutputAsMeshedRegion(0)
            log.append("Mesh: generic MeshProvider OK")
        except Exception as e:
            log.append("Mesh: generic MeshProvider basarisiz -> {0}".format(str(e)))
    return mesh

def _coords_from_field(cfield, coords):
    ids = list(cfield.ScopingIds)
    data = list(cfield.Data)
    for k in range(len(ids)):
        coords[ids[k]] = (data[k * 3], data[k * 3 + 1], data[k * 3 + 2])

def build_coords_dict(ds, dpf_model, mesh, log):
    """NodeID -> (x, y, z). Donen: (coords_dict, length_unit)"""
    coords = {}
    unit = ""
    if mesh is None:
        log.append("KOORDINAT: Mesh yok, koordinat okunamadi.")
        return coords, unit
    try:
        unit = str(mesh.Unit)
    except:
        unit = ""

    # Yontem 1: Generic operator
    try:
        op = dpf.Operator("mesh::node_coordinates")
        op.Connect(7, mesh)
        cfield = op.GetOutputAsField(0)
        _coords_from_field(cfield, coords)
        try:
            u2 = str(cfield.Unit)
            if u2: unit = u2
        except: pass
        if len(coords) > 0:
            log.append("KOORDINAT: Yontem 1 (generic) OK, {0} node".format(len(coords)))
            return coords, unit
    except Exception as e:
        log.append("KOORDINAT: Yontem 1 basarisiz -> {0}".format(str(e)))

    # Yontem 2: Wrapper operator
    try:
        cop = dpf.operators.mesh.node_coordinates()
        cop.inputs.mesh.Connect(mesh)
        try:
            cfield = cop.outputs.coordinates.GetData()
        except:
            cfield = cop.GetOutputAsField(0)
        _coords_from_field(cfield, coords)
        try:
            u2 = str(cfield.Unit)
            if u2: unit = u2
        except: pass
        if len(coords) > 0:
            log.append("KOORDINAT: Yontem 2 (wrapper) OK, {0} node".format(len(coords)))
            return coords, unit
    except Exception as e:
        log.append("KOORDINAT: Yontem 2 basarisiz -> {0}".format(str(e)))

    # Yontem 3: NodesCoordinatesField
    try:
        cfield = mesh.NodesCoordinatesField
        _coords_from_field(cfield, coords)
        if len(coords) > 0:
            log.append("KOORDINAT: Yontem 3 (NodesCoordinatesField) OK, {0} node".format(len(coords)))
            return coords, unit
    except Exception as e:
        log.append("KOORDINAT: Yontem 3 basarisiz -> {0}".format(str(e)))

    # Yontem 4: mesh.Nodes dongusu
    try:
        cnt = 0
        for n in mesh.Nodes:
            try:
                nid = n.Id
            except:
                continue
            try:
                coords[nid] = (n.X, n.Y, n.Z)
                cnt += 1
            except:
                try:
                    c = n.Coordinates
                    coords[nid] = (c[0], c[1], c[2])
                    cnt += 1
                except:
                    continue
        if cnt > 0:
            log.append("KOORDINAT: Yontem 4 (mesh.Nodes) OK, {0} node".format(cnt))
            return coords, unit
    except Exception as e:
        log.append("KOORDINAT: Yontem 4 basarisiz -> {0}".format(str(e)))

    log.append("KOORDINAT: Hicbir yontem calismadi.")
    return coords, unit

# ------------------- NAMED SELECTION RESOLUTION ------------------------
_ns_cache = {}

def _rst_ns_scoping(ds, ns_name, location):
    """RST icindeki component'ten scoping dener. location: 'Nodal'/'Elemental'."""
    for nm in [ns_name, ns_name.upper()]:
        # Wrapper
        try:
            op = dpf.operators.scoping.on_named_selection()
            op.inputs.requested_location.Connect(location)
            op.inputs.named_selection_name.Connect(nm)
            op.inputs.data_sources.Connect(ds)
            sc = op.outputs.mesh_scoping.GetData()
            ids = list(sc.Ids)
            if len(ids) > 0:
                return ids
        except:
            pass
        # Generic
        try:
            op = dpf.Operator("scoping_provider_by_ns")
            op.Connect(0, location)
            op.Connect(1, nm)
            op.Connect(4, ds)
            sc = op.GetOutputAsScoping(0)
            ids = list(sc.Ids)
            if len(ids) > 0:
                return ids
        except:
            pass
    return None

def _find_model_ns(ns_name):
    """Acik modeldeki NamedSelection objesini ismiyle bulur."""
    try:
        for item in ExtAPI.DataModel.Project.Model.NamedSelections.Children:
            if item.Name == ns_name:
                return item
    except:
        pass
    return None

def _ns_node_ids_from_mesh(ns):
    """
    Herhangi bir NS'i (mesh-node / mesh-element / geometrik edge-face-body)
    acik modelin mesh'i uzerinden NODE id listesine cevirir.
    Sonradan olusturulup henuz rst'ye yazilmamis NS'ler icin de calisir.
    """
    try:
        loc = ns.Location
        st = str(loc.SelectionType)
    except:
        return None

    out = []
    seen = {}

    def _add(i):
        if i not in seen:
            seen[i] = True
            out.append(i)

    md = None
    try:
        md = ExtAPI.DataModel.MeshDataByName("Global")
    except:
        md = None

    # 1) Zaten node bazli NS
    try:
        if "MeshNode" in st:
            for i in loc.Ids:
                _add(i)
            if out:
                return out
    except:
        pass

    # 2) Element bazli NS -> elemanlarin node'lari
    try:
        if "MeshElement" in st and md is not None:
            for eid in loc.Ids:
                try:
                    el = md.ElementById(eid)
                    for nid in el.NodeIds:
                        _add(nid)
                except:
                    continue
            if out:
                return out
    except:
        pass

    # 3) Geometrik NS (edge / face / body) -> mesh region node'lari
    if md is not None:
        try:
            for gid in loc.Ids:
                try:
                    reg = md.MeshRegionById(gid)
                except:
                    continue
                try:
                    for nid in reg.NodeIds:
                        _add(nid)
                except:
                    pass
            if out:
                return out
        except:
            pass

    return out if out else None

def _ui_node_coords_for_ns(ns, ui_ids=None):
    """
    Geometrik/element/node NS'i acik modelin mesh'i (MeshDataByName) uzerinden
    {ui_node_id: (x, y, z)} sozlugune cevirir.
    Bu koordinatlar UI mesh'inden gelir; rst node ID'lerine eslemek icin kullanilir.
    """
    if ui_ids is None:
        ui_ids = _ns_node_ids_from_mesh(ns)
    if not ui_ids:
        return None
    try:
        md = ExtAPI.DataModel.MeshDataByName("Global")
    except:
        return None

    coords = {}
    for nid in ui_ids:
        try:
            nd = md.NodeById(nid)
            coords[nid] = (nd.X, nd.Y, nd.Z)
        except:
            continue
    return coords if coords else None

# Koordinat -> rst node ID haritasi (DPF mesh'inden, bir kere kurulur)
_coord_key_map = {"built": False, "grid": {}, "cell": 1.0, "rst_maxabs": 1.0}

def _ui_mean_abs(ui_coords):
    s = 0.0
    n = 0
    for (x, y, z) in ui_coords.values():
        s += abs(x) + abs(y) + abs(z)
        n += 3
        if n >= 600:
            break
    return (s / n) if n else 0.0

def _rst_mean_abs(coords):
    s = 0.0
    n = 0
    for (x, y, z) in coords.values():
        s += abs(x) + abs(y) + abs(z)
        n += 3
        if n >= 600:
            break
    return (s / n) if n else 0.0

def build_coord_to_rstid(coords):
    """
    DPF coords ({rst_nid: (x,y,z)}) uzerinden uzamsal hucre (grid) haritasi kurar.
    Hucre boyutu modelin tipik boyutuna gore secilir, boylece en-yakin-node
    aramasi yapilabilir. Birim farki UI tarafinda olceklenerek giderilir.
    """
    if _coord_key_map["built"]:
        return

    maxabs = 0.0
    for (x, y, z) in coords.values():
        m = max(abs(x), abs(y), abs(z))
        if m > maxabs:
            maxabs = m
    if maxabs <= 0:
        maxabs = 1.0

    # Hucre boyutu: model boyutunun ~1e-4'u (komsu node'lardan kucuk olmali)
    cell = maxabs * 1.0e-4
    if cell <= 0:
        cell = 1.0e-6

    grid = {}
    for rid, (x, y, z) in coords.items():
        gk = (int(_math.floor(x / cell)),
              int(_math.floor(y / cell)),
              int(_math.floor(z / cell)))
        grid.setdefault(gk, []).append((rid, x, y, z))

    _coord_key_map["grid"] = grid
    _coord_key_map["cell"] = cell
    _coord_key_map["rst_maxabs"] = maxabs
    _coord_key_map["built"] = True

def _nearest_rst_id(x, y, z, tol2):
    """Verilen (x,y,z)'ye en yakin rst node ID'sini grid'den bulur.
    tol2 = izin verilen maksimum mesafe^2. Yoksa None."""
    grid = _coord_key_map["grid"]
    cell = _coord_key_map["cell"]
    gx = int(_math.floor(x / cell))
    gy = int(_math.floor(y / cell))
    gz = int(_math.floor(z / cell))
    best_id = None
    best_d2 = None
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                bucket = grid.get((gx + dx, gy + dy, gz + dz))
                if not bucket:
                    continue
                for (rid, rx, ry, rz) in bucket:
                    d2 = (rx - x) ** 2 + (ry - y) ** 2 + (rz - z) ** 2
                    if best_d2 is None or d2 < best_d2:
                        best_d2 = d2
                        best_id = rid
    if best_id is not None and best_d2 is not None and best_d2 <= tol2:
        return best_id
    return None

def _detect_ui_scale(ui_coords, coords):
    """
    UI koordinatlari ile DPF coords arasindaki olcek faktorunu tahmin eder.
    Donen: ui_value * scale ~= rst_value olacak sekilde scale.
    mm(UI) vs m(rst) gibi durumlar icin tipik degerler: 1, 0.001, 1000.
    """
    ui_m = _ui_mean_abs(ui_coords)
    rst_m = _rst_mean_abs(coords)
    if ui_m <= 0 or rst_m <= 0:
        return 1.0
    raw = rst_m / ui_m
    # En yakin "makul" olcege oturt
    candidates = [1.0, 0.001, 1000.0, 0.01, 100.0, 0.0254, 1.0/0.0254]
    best = 1.0
    best_err = None
    for c in candidates:
        err = abs(_math.log(raw) - _math.log(c)) if (raw > 0 and c > 0) else 1e9
        if best_err is None or err < best_err:
            best_err = err
            best = c
    # Eger raw zaten 1'e cok yakinsa olcek yok
    if 0.8 < raw < 1.25:
        return 1.0
    return best

FAST_NS_SAMPLE = 400      # nodes whose UI coordinates are compared with the RST node of the SAME id


def _fast_ns_by_id(ns, fc, ui_ids, log):
    """UI node id == RST node id (normal case): verified on a sample of nodes by coordinate,
    then all ids are used directly (no per-node UI coordinate reads).  None -> use the full match."""
    try:
        md = ExtAPI.DataModel.MeshDataByName("Global")
        n = len(ui_ids)
        if n == 0:
            return None
        k = min(FAST_NS_SAMPLE, n)
        step = max(1, n // k)
        smp = [ui_ids[i] for i in range(0, n, step)][:k]
        if ui_ids[-1] not in smp:
            smp.append(ui_ids[-1])
        sdict = {}
        for nid in smp:
            nd = md.NodeById(nid)
            sdict[nid] = (nd.X, nd.Y, nd.Z)
        sids = list(sdict.keys())
        scale = _detect_ui_scale(sdict, fc)
        flat = []
        for nid in sids:
            flat.extend(sdict[nid])
        cell = float(fc.grid.Cell)
        ok = int(fc.grid.CheckIds(sids, flat, scale, cell * cell * 0.25))
        if ok != len(sids):
            log.append("NS fast path: id check {0}/{1} -> full coordinate match".format(ok, len(sids)))
            return None
        ids = list(fc.grid.FilterIds(list(ui_ids)))
        log.append("NS fast path: UI id == RST id (sample {0}/{0}, scale {1}) -> {2} of {3} nodes".format(
            len(sids), scale, len(ids), n))
        return ids if ids else None
    except Exception as ex:
        log.append("NS fast path failed -> {0}".format(safe_str(ex).split("\n")[0]))
        return None


def map_ui_ns_to_rst_ids(ns, coords, log, return_detail=False):
    """
    Geometrik (rst'de OLMAYAN) NS'in node'larini UI koordinatlari uzerinden
    DPF mesh'indeki rst node ID'lerine esler (en-yakin-node + otomatik olcek).
    """
    ui_ids = None
    if isinstance(coords, FastCoords):
        t_f = time.time()
        ui_ids = _ns_node_ids_from_mesh(ns)
        log.append("TIME NS UI node ids: {0:.2f} s".format(time.time() - t_f))
        if ui_ids:
            fast = _fast_ns_by_id(ns, coords, ui_ids, log)
            if fast:
                if return_detail:
                    return fast, "fast path (id check)"
                return fast
    ui_coords = _ui_node_coords_for_ns(ns, ui_ids)
    if not ui_coords:
        if return_detail:
            return None, "UI mesh'inden NS node koordinati alinamadi."
        return None

    if isinstance(coords, FastCoords):
        return _map_ui_native(ns, ui_coords, coords, log, return_detail)
    build_coord_to_rstid(coords)
    cell = _coord_key_map["cell"]
    scale = _detect_ui_scale(ui_coords, coords)

    # Tolerans: hucre boyutunun yarisi (ayni mesh oldugu icin cok kucuk olmali)
    tol = cell * 0.5
    tol2 = tol * tol

    rst_ids = []
    seen = {}
    miss = 0
    for ui_nid, (x, y, z) in ui_coords.items():
        sx, sy, sz = x * scale, y * scale, z * scale
        rid = _nearest_rst_id(sx, sy, sz, tol2)
        if rid is None:
            miss += 1
            continue
        if rid not in seen:
            seen[rid] = True
            rst_ids.append(rid)

    detail = ("UI node: {0}, eslesen rst node: {1}, eslesmeyen: {2}, "
              "olcek(ui->rst): {3}, hucre: {4:.3e}".format(
                  len(ui_coords), len(rst_ids), miss, scale, cell))
    log.append("NS koordinat eslemesi -> " + detail)

    result = rst_ids if rst_ids else None
    if return_detail:
        return result, detail
    return result

def _ns_elem_ids_from_mesh(ns):
    """NS'i acik modelin mesh'i uzerinden ELEMENT id listesine cevirir."""
    try:
        loc = ns.Location
        st = str(loc.SelectionType)
    except:
        return None

    out = []
    seen = {}

    def _add(i):
        if i not in seen:
            seen[i] = True
            out.append(i)

    # 1) Zaten element bazli NS
    try:
        if "MeshElement" in st:
            for i in loc.Ids:
                _add(i)
            if out:
                return out
    except:
        pass

    # 2) Geometrik NS -> mesh region elementleri
    try:
        md = ExtAPI.DataModel.MeshDataByName("Global")
        for gid in loc.Ids:
            try:
                reg = md.MeshRegionById(gid)
            except:
                continue
            try:
                for eid in reg.ElementIds:
                    _add(eid)
            except:
                pass
        if out:
            return out
    except:
        pass

    return out if out else None

def _model_ns_ids(ns_name, want_elements):
    """Acik Mechanical modelindeki NS'ten node/element ID'leri toplar
    (edge/face/body NS'leri mesh uzerinden donusturerek)."""
    ns = _find_model_ns(ns_name)
    if ns is None:
        return None
    if want_elements:
        return _ns_elem_ids_from_mesh(ns)
    else:
        return _ns_node_ids_from_mesh(ns)

def resolve_ns_ids(ds, ns_name, want_elements, log, coords=None):
    """
    NS -> RST node/element id listesi. Cache'li.

    NODE icin (want_elements=False):
      1) rst component (NS rst'de tanimliysa) -> ID'ler birebir rst uzayinda.
      2) NS rst'de yoksa: UI mesh'inden NS node KOORDINATLARINI al, DPF mesh
         koordinatlariyla eslestirip RST node ID'lerine cevir. (UI node ID'leri
         ile rst node ID'leri farkli olabildigi icin dogrudan ID kullanmiyoruz.)
    ELEMENT icin (want_elements=True):
      1) rst component, 2) UI mesh element ID'leri (genelde rst ile ortustugu
         varsayilir; ENF zaten eleman scoping + node connectivity ile filtrelenir).
    """
    key = (ns_name, want_elements)
    if key in _ns_cache:
        return _ns_cache[key]
    location = "Elemental" if want_elements else "Nodal"

    # 0) fast: UI node ids == RST node ids (checked on a sample by coordinate) -> no DPF NS lookup
    if (not want_elements) and isinstance(coords, FastCoords):
        try:
            ns0 = _find_model_ns(ns_name)
            if ns0 is not None:
                ui_ids0 = _ns_node_ids_from_mesh(ns0)
                if ui_ids0:
                    ids = _fast_ns_by_id(ns0, coords, ui_ids0, log)
                    if ids:
                        _ns_cache[key] = ids
                        return ids
        except Exception as ex:
            log.append("NS fast path (first) failed -> {0}".format(safe_str(ex).split("\n")[0]))

    # 1) rst icindeki component (varsa en kesin)
    t_rs = time.time()
    ids = _rst_ns_scoping(ds, ns_name, location)
    log.append("TIME NS rst component lookup: {0:.2f} s".format(time.time() - t_rs))
    if ids:
        log.append("NS '{0}' ({1}): RST component'ten {2} id".format(ns_name, location, len(ids)))
        _ns_cache[key] = ids
        return ids

    # 2) NS rst'de yok -> acik modelden coz
    ns = _find_model_ns(ns_name)
    if ns is None:
        log.append("NS '{0}' ({1}): COZULEMEDI (modelde yok)".format(ns_name, location))
        _ns_cache[key] = None
        return None

    if want_elements:
        ids = _ns_elem_ids_from_mesh(ns)
        if ids:
            log.append("NS '{0}' (Elemental): Model mesh'inden {1} eleman".format(ns_name, len(ids)))
            _ns_cache[key] = ids
            return ids
    else:
        # Koordinat eslemesi (UI -> rst). NS rst'de yok, UI ID'leri rst ile
        # ayni olmayabilir; bu yuzden DAIMA koordinattan eslenir.
        if coords:
            ids = map_ui_ns_to_rst_ids(ns, coords, log)
            if ids:
                _ns_cache[key] = ids
                return ids
            log.append("NS '{0}' (Nodal): koordinat eslemesi BASARISIZ "
                       "(birim/olcek uyumsuz olabilir).".format(ns_name))
        else:
            log.append("NS '{0}' (Nodal): coords yok, eslenemez.".format(ns_name))

    log.append("NS '{0}' ({1}): COZULEMEDI".format(ns_name, location))
    _ns_cache[key] = None
    return None

def _is_solver_generated(name):
    """
    Solver'in otomatik olusturdugu NS'leri tespit eder:
    - Alt cizgi ile baslayan (_FIXEDSU, _INTERNAL vb.)
    - Tamamen buyuk harf + rakam, alt cizgi veya bosluk YOK
      (FIXEDSU, CONTACTSF, SYMBC, ABC123 vb.)
    Kullanici NS'leri genelde kucuk harf icerir veya alt cizgi/bosluk iceren
    karisik formattadir (NS_Edge_1, Force_Boundary, deneme_edge vb.).
    """
    s = name.strip()
    if not s:
        return True
    if s.startswith("_"):
        return True
    # Tamamen buyuk harf + rakam, IC BOSLUK veya ALT CIZGI YOK
    # (FIXEDSU, CONTACTSF, SYMBC, ABC123 gibi)
    stripped = s.replace("-", "")
    if stripped == stripped.upper() and stripped.isalnum():
        return True
    return False

def collect_ns_names(ds, dpf_model):
    """
    Combo listesi: oncelikle model agacindaki kullanici NS'leri.
    RST'den gelen solver-generated NS'ler (FIXEDSU vb.) filtrelenir.
    Model agaci bos ise DPF NS'leri fallback olarak kullanilir
    (yine de solver-generated olanlar atlanir).
    """
    names = []
    seen = {}

    # 1) Model agaci: kullanicinin olusturdugu NS'ler
    try:
        for item in ExtAPI.DataModel.Project.Model.NamedSelections.Children:
            nm = item.Name
            if nm not in seen and not _is_solver_generated(nm):
                seen[nm] = True
                names.append(nm)
    except:
        pass

    # 2) DPF fallback: sadece model agaci bossa ve solver-generated degilse
    if not names:
        try:
            for nm in dpf_model.AvailableNamedSelections:
                s = str(nm)
                if s not in seen and not _is_solver_generated(s):
                    seen[s] = True
                    names.append(s)
        except:
            pass

    return names


def _element_node_ids(mesh, eid):
    el = None
    try:
        el = mesh.ElementById(eid)
    except:
        el = None
    if el is None:
        return None
    try:
        return list(el.NodeIds)
    except:
        pass
    try:
        return [n.Id for n in el.Nodes]
    except:
        pass
    try:
        return list(el.CornerNodeIds)
    except:
        pass
    return None

def _make_temp_op(thermal):
    """Thermal (.rth) -> result.temperature; structural (.rst) -> BFE structural_temperature."""
    if thermal:
        try:
            return dpf.operators.result.temperature()
        except:
            pass
    return dpf.operators.result.structural_temperature()

def get_temp_node_map(ds, mesh, set_id, node_id_set, log, thermal=False):
    """
    BFE / structural temperature -> {nid: T}.
    Once Nodal lokasyon denenir; olmazsa ElementalNodal + connectivity.
    """
    # Deneme 1: Nodal
    try:
        op = _make_temp_op(thermal)
        op.inputs.data_sources.Connect(ds)
        op.inputs.time_scoping.Connect([set_id])
        try:
            op.inputs.requested_location.Connect("Nodal")
        except:
            pass
        fc = op.outputs.fields_container.GetData()
        out = {}
        nfields = fc_count(fc)
        for fi in range(nfields):
            field = fc_get_field(fc, fi)
            ids = list(field.ScopingIds)
            data = list(field.Data)
            try:
                comp = int(field.ComponentCount)
            except:
                comp = 1
            for k in range(len(ids)):
                nid = ids[k]
                if nid in node_id_set and nid not in out:
                    out[nid] = data[k * comp]
        if len(out) > 0:
            log.append("TEMP set {0}: Nodal lokasyon OK, {1} node".format(set_id, len(out)))
            return out
        log.append("TEMP set {0}: Nodal lokasyon 0 node dondu, ElementalNodal denenecek".format(set_id))
    except Exception as e:
        log.append("TEMP set {0}: Nodal basarisiz ({1}), ElementalNodal denenecek".format(set_id, str(e)))

    # Deneme 2: ElementalNodal + connectivity (orijinal parse_temp_file gibi
    # node basina son gelen deger yazilir)
    out = {}
    try:
        op = _make_temp_op(thermal)
        op.inputs.data_sources.Connect(ds)
        op.inputs.time_scoping.Connect([set_id])
        fc = op.outputs.fields_container.GetData()
        nfields = fc_count(fc)
        for fi in range(nfields):
            field = fc_get_field(fc, fi)
            try:
                comp = int(field.ComponentCount)
            except:
                comp = 1
            try:
                field_elem_ids = list(field.ScopingIds)
            except:
                field_elem_ids = []
            for eid in field_elem_ids:
                try:
                    vals = list(field.GetEntityDataById(eid))
                except:
                    continue
                nn = len(vals) // comp if comp > 0 else 0
                node_ids = _element_node_ids(mesh, eid)
                if node_ids is None:
                    continue
                limit = min(nn, len(node_ids))
                for j in range(limit):
                    nid = node_ids[j]
                    if nid in node_id_set:
                        out[nid] = vals[j * comp]
        log.append("TEMP set {0}: ElementalNodal ile {1} node".format(set_id, len(out)))
    except Exception as e:
        log.append("TEMP set {0}: ElementalNodal de basarisiz -> {1}".format(set_id, str(e)))
    return out

SLF_SRC = r'''using System;
using System.Collections;
using System.Collections.Generic;

namespace SLF
{
    public static class Conv
    {
        public static double[] ToD(object o)
        {
            double[] d = o as double[];
            if (d != null) return d;
            IList<double> ld = o as IList<double>;
            if (ld != null)
            {
                d = new double[ld.Count];
                for (int i = 0; i < d.Length; i++) d[i] = ld[i];
                return d;
            }
            List<double> l = new List<double>();
            foreach (object x in (IEnumerable)o) l.Add(Convert.ToDouble(x));
            return l.ToArray();
        }

        public static int[] ToI(object o)
        {
            int[] d = o as int[];
            if (d != null) return d;
            IList<int> ld = o as IList<int>;
            if (ld != null)
            {
                d = new int[ld.Count];
                for (int i = 0; i < d.Length; i++) d[i] = ld[i];
                return d;
            }
            List<int> l = new List<int>();
            foreach (object x in (IEnumerable)o) l.Add(Convert.ToInt32(x));
            return l.ToArray();
        }
    }

    // ---- per node running max/min strain and max temperature over all result sets
    public class Acc
    {
        Dictionary<int, int> idx;
        public int[] Ids;
        public double[] Smax, Smin, Tmax;
        public bool[] HasS, HasT;

        public Acc(object nodeIds)
        {
            Ids = Conv.ToI(nodeIds);
            int n = Ids.Length;
            idx = new Dictionary<int, int>(n);
            for (int i = 0; i < n; i++) idx[Ids[i]] = i;
            Smax = new double[n]; Smin = new double[n]; Tmax = new double[n];
            HasS = new bool[n]; HasT = new bool[n];
        }

        public int AddStrain(object ids, object data, int comp)
        {
            int[] id = Conv.ToI(ids);
            double[] d = Conv.ToD(data);
            if (comp < 1) comp = 1;
            int cnt = 0;
            for (int k = 0; k < id.Length; k++)
            {
                int j;
                if (!idx.TryGetValue(id[k], out j)) continue;
                int p = k * comp;
                if (p >= d.Length) break;
                double v = d[p];
                if (!HasS[j]) { Smax[j] = v; Smin[j] = v; HasS[j] = true; }
                else
                {
                    if (v > Smax[j]) Smax[j] = v;
                    if (v < Smin[j]) Smin[j] = v;
                }
                cnt++;
            }
            return cnt;
        }

        public int AddTemp(object ids, object data, int comp)
        {
            int[] id = Conv.ToI(ids);
            double[] d = Conv.ToD(data);
            if (comp < 1) comp = 1;
            int cnt = 0;
            for (int k = 0; k < id.Length; k++)
            {
                int j;
                if (!idx.TryGetValue(id[k], out j)) continue;
                int p = k * comp;
                if (p >= d.Length) break;
                double v = d[p];
                if (!HasT[j] || v > Tmax[j]) { Tmax[j] = v; HasT[j] = true; }
                cnt++;
            }
            return cnt;
        }

        public void SetTemp(int nid, double t)
        {
            int j;
            if (!idx.TryGetValue(nid, out j)) return;
            if (!HasT[j] || t > Tmax[j]) { Tmax[j] = t; HasT[j] = true; }
        }


        // ---------- SIGNED equivalent strain: sign(EPTO1+EPTO3) * EPTOEQV, accumulated per set ----------
        double[] wEq, wT; bool[] wHasEq, wHasT;
        public long NegCount, SignTotal;
        public string ShearInfo = "";

        public void SetBegin()
        {
            int n = Ids.Length;
            if (wEq == null)
            {
                wEq = new double[n]; wT = new double[n * 6];
                wHasEq = new bool[n]; wHasT = new bool[n];
            }
            else
            {
                Array.Clear(wEq, 0, n); Array.Clear(wT, 0, n * 6);
                Array.Clear(wHasEq, 0, n); Array.Clear(wHasT, 0, n);
            }
        }

        // equivalent strain (several fields of one set are added: elastic + plastic)
        public int SetAddEqv(object ids, object data, int comp)
        {
            int[] id = Conv.ToI(ids);
            double[] d = Conv.ToD(data);
            if (comp < 1) comp = 1;
            int cnt = 0;
            for (int k = 0; k < id.Length; k++)
            {
                int j;
                if (!idx.TryGetValue(id[k], out j)) continue;
                int p = k * comp;
                if (p >= d.Length) break;
                wEq[j] += d[p]; wHasEq[j] = true; cnt++;
            }
            return cnt;
        }

        // strain tensor xx,yy,zz,xy,yz,xz (elastic + plastic are added)
        public int SetAddTensor(object ids, object data, int comp)
        {
            if (comp < 6) return -1;
            int[] id = Conv.ToI(ids);
            double[] d = Conv.ToD(data);
            int cnt = 0;
            for (int k = 0; k < id.Length; k++)
            {
                int j;
                if (!idx.TryGetValue(id[k], out j)) continue;
                int p = k * comp;
                if (p + 5 >= d.Length) break;
                int o = j * 6;
                for (int c = 0; c < 6; c++) wT[o + c] += d[p + c];
                wHasT[j] = true; cnt++;
            }
            return cnt;
        }

        public static void Principals(double xx, double yy, double zz, double xy, double yz, double xz,
                                      out double e1, out double e2, out double e3)
        {
            double p1 = xy * xy + yz * yz + xz * xz;
            double q = (xx + yy + zz) / 3.0;
            if (p1 <= 0.0)
            {
                double a0 = xx, b0 = yy, c0 = zz, t;
                if (a0 < b0) { t = a0; a0 = b0; b0 = t; }
                if (b0 < c0) { t = b0; b0 = c0; c0 = t; }
                if (a0 < b0) { t = a0; a0 = b0; b0 = t; }
                e1 = a0; e2 = b0; e3 = c0; return;
            }
            double a = xx - q, b = yy - q, c = zz - q;
            double p = Math.Sqrt((a * a + b * b + c * c + 2.0 * p1) / 6.0);
            double det = (a * (b * c - yz * yz) - xy * (xy * c - yz * xz) + xz * (xy * yz - b * xz)) / (p * p * p);
            double r = Math.Max(-1.0, Math.Min(1.0, det / 2.0));
            double phi = Math.Acos(r) / 3.0;
            e1 = q + 2.0 * p * Math.Cos(phi);
            e3 = q + 2.0 * p * Math.Cos(phi + 2.0 * Math.PI / 3.0);
            e2 = 3.0 * q - e1 - e3;
        }

        // DPF may give tensorial or engineering shear: for elastic strain eqv/dev is constant (1/(1+nu))
        // only for the correct convention.  Returns 1.0 (tensorial) or 0.5 (engineering, halve it).
        public double DetectShear()
        {
            int n = Ids.Length;
            double vmax = 0.0;
            for (int i = 0; i < n; i++) if (wHasEq[i] && wHasT[i] && wEq[i] > vmax) vmax = wEq[i];
            int cnt = 0;
            for (int i = 0; i < n; i++) if (wHasEq[i] && wHasT[i] && wEq[i] > 1e-3 * vmax) cnt++;
            int step = cnt / 3000 + 1, k = 0;
            double[] s1 = new double[2], s2 = new double[2]; int[] m = new int[2];
            for (int i = 0; i < n; i++)
            {
                if (!(wHasEq[i] && wHasT[i] && wEq[i] > 1e-3 * vmax)) continue;
                if ((k++ % step) != 0) continue;
                int o = i * 6;
                for (int f = 0; f < 2; f++)
                {
                    double fac = f == 0 ? 1.0 : 0.5, e1, e2, e3;
                    Principals(wT[o], wT[o + 1], wT[o + 2], wT[o + 3] * fac, wT[o + 4] * fac, wT[o + 5] * fac,
                               out e1, out e2, out e3);
                    double dev = Math.Sqrt(0.5 * ((e1 - e2) * (e1 - e2) + (e2 - e3) * (e2 - e3) + (e3 - e1) * (e3 - e1)));
                    if (dev > 0.0) { double rr = wEq[i] / dev; s1[f] += rr; s2[f] += rr * rr; m[f]++; }
                }
            }
            double[] cv = new double[2], mean = new double[2];
            for (int f = 0; f < 2; f++)
            {
                if (m[f] >= 3)
                {
                    mean[f] = s1[f] / m[f];
                    double var = Math.Max(s2[f] / m[f] - mean[f] * mean[f], 0.0);
                    cv[f] = mean[f] > 0.0 ? Math.Sqrt(var) / mean[f] : 9e9;
                }
                else cv[f] = 9e9;
            }
            double best = (cv[0] <= cv[1]) ? 1.0 : 0.5;
            if (cv[0] >= 9e9 && cv[1] >= 9e9) best = 1.0;
            ShearInfo = string.Format(System.Globalization.CultureInfo.InvariantCulture,
                "shear factor 1.0: ratio {0:F4} (nu={1:F3}) spread {2:G3};  factor 0.5: ratio {3:F4} (nu={4:F3}) spread {5:G3}  -> {6}",
                mean[0], mean[0] > 0 ? 1.0 / mean[0] - 1.0 : 0.0, cv[0],
                mean[1], mean[1] > 0 ? 1.0 / mean[1] - 1.0 : 0.0, cv[1],
                best == 1.0 ? "tensorial" : "engineering (halved)");
            return best;
        }

        // finish a set: signed value -> running max / min
        public int SetEnd(double shear, double tol)
        {
            int n = Ids.Length, cnt = 0;
            for (int i = 0; i < n; i++)
            {
                if (!wHasEq[i]) continue;
                double v = wEq[i], sg = 1.0;
                if (wHasT[i])
                {
                    int o = i * 6;
                    double e1, e2, e3;
                    Principals(wT[o], wT[o + 1], wT[o + 2], wT[o + 3] * shear, wT[o + 4] * shear, wT[o + 5] * shear,
                               out e1, out e2, out e3);
                    double sm = e1 + e3, sc = Math.Max(Math.Abs(e1), Math.Abs(e3));
                    if (sc > 0.0 && sm < 0.0 && -sm > tol * sc) sg = -1.0;
                }
                v *= sg;
                SignTotal++; if (sg < 0.0) NegCount++;
                if (!HasS[i]) { Smax[i] = v; Smin[i] = v; HasS[i] = true; }
                else
                {
                    if (v > Smax[i]) Smax[i] = v;
                    if (v < Smin[i]) Smin[i] = v;
                }
                cnt++;
            }
            return cnt;
        }

        public int StrainCount()
        {
            int c = 0;
            for (int i = 0; i < HasS.Length; i++) if (HasS[i]) c++;
            return c;
        }

        public int TempCount()
        {
            int c = 0;
            for (int i = 0; i < HasT.Length; i++) if (HasT[i]) c++;
            return c;
        }

        public int IndexOf(int nid)
        {
            int j;
            return idx.TryGetValue(nid, out j) ? j : -1;
        }
    }

    // ---- node cycle (same formulas as the Python node_cycle / interp_cycle / compute_nodes)
    public class CycRes
    {
        public int Nf;
        public int[] Ids;
        public double[] Smax, Smin, Tmax, Cyc, Fin;
    }

    public static class Cyc
    {
        public static double Node(double A, double b, double B1, double B2,
                                  double smax, double smin, double cap)
        {
            if (smax < smin) { double t = smax; smax = smin; smin = t; }
            if (smax <= 0.0) { double t2 = smax; smax = smin; smin = t2; }
            if (smax == 0.0) return cap;
            double B3 = smin / smax;
            double B7 = (smax - smin) / 2.0;
            if (B3 == 1.0 || B7 == 0.0) return cap;
            double bas = 1.0 - B2;
            if (bas <= 0.0) return cap;
            double B10 = ((B7 * (2.0 / (1.0 - B3))) * Math.Pow(1.0 - B3, B1)) / Math.Pow(bas, B1);
            double B11 = B2 * B10;
            double B12 = B10 - B11;
            if (B12 == 0.0 || Math.Abs(B12) < 1e-300) return cap;
            double c = A * Math.Pow(Math.Abs(B12), b);
            if (double.IsNaN(c) || c > cap) return cap;
            return Math.Max(c, 0.0);
        }

        public static double Interp(double[] temps, double[] cyc, int off, int n, double t, double cap)
        {
            if (n == 1) return Math.Min(Math.Max(cyc[off], 0.0), cap);
            int i;
            if (t <= temps[0]) i = 0;
            else if (t >= temps[n - 1]) i = n - 2;
            else
            {
                i = 0;
                while (i < n - 2 && t > temps[i + 1]) i++;
            }
            double t0 = temps[i], t1 = temps[i + 1];
            double c0 = cyc[off + i], c1 = cyc[off + i + 1];
            double c = c0 + (c1 - c0) * (t - t0) / (t1 - t0);
            return Math.Min(Math.Max(c, 0.0), cap);
        }

        // temps sorted ascending; A,b,w,r per temperature.  Result sorted by (final cycle, node id).
        public static CycRes Compute(Acc acc, object nsIds, object temps0, object A0, object b0,
                                     object w0, object r0, double cap)
        {
            double[] temps = Conv.ToD(temps0), A = Conv.ToD(A0), b = Conv.ToD(b0);
            double[] w = Conv.ToD(w0), r = Conv.ToD(r0);
            int nf = temps.Length;
            int[] ns = Conv.ToI(nsIds);
            List<int> sel = new List<int>(ns.Length);
            for (int k = 0; k < ns.Length; k++)
            {
                int j = acc.IndexOf(ns[k]);
                if (j < 0 || !acc.HasS[j]) continue;
                if (nf > 1 && !acc.HasT[j]) continue;
                sel.Add(j);
            }
            int n = sel.Count;
            double[] cyc = new double[n * nf];
            double[] fin = new double[n];
            double[] tm = new double[n];
            for (int q = 0; q < n; q++)
            {
                int j = sel[q];
                double smax = acc.Smax[j], smin = acc.Smin[j];
                for (int f = 0; f < nf; f++)
                    cyc[q * nf + f] = Node(A[f], b[f], w[f], r[f], smax, smin, cap);
                double t = acc.HasT[j] ? acc.Tmax[j] : temps[0];
                tm[q] = t;
                fin[q] = Interp(temps, cyc, q * nf, nf, t, cap);
            }
            int[] order = new int[n];
            for (int q = 0; q < n; q++) order[q] = q;
            Array.Sort(order, delegate(int p1, int p2)
            {
                int c = fin[p1].CompareTo(fin[p2]);
                if (c != 0) return c;
                return acc.Ids[sel[p1]].CompareTo(acc.Ids[sel[p2]]);
            });
            CycRes res = new CycRes();
            res.Nf = nf;
            res.Ids = new int[n]; res.Smax = new double[n]; res.Smin = new double[n];
            res.Tmax = new double[n]; res.Fin = new double[n]; res.Cyc = new double[n * nf];
            for (int q = 0; q < n; q++)
            {
                int o = order[q], j = sel[o];
                res.Ids[q] = acc.Ids[j]; res.Smax[q] = acc.Smax[j]; res.Smin[q] = acc.Smin[j];
                res.Tmax[q] = tm[o]; res.Fin[q] = fin[o];
                for (int f = 0; f < nf; f++) res.Cyc[q * nf + f] = cyc[o * nf + f];
            }
            return res;
        }
    }

    // ---- spatial grid of the RST node coordinates: UI node -> RST node id
    public class Grid
    {
        public double Cell, MaxAbs;
        public int N;
        int[] ids, next;
        double[] x, y, z;
        Dictionary<long, int> head;

        static long Key(long a, long b, long c)
        {
            unchecked { return (a * 73856093L) ^ (b * 19349663L) ^ (c * 83492791L); }
        }

        public Grid(object ids0, object xyz0)
        {
            ids = Conv.ToI(ids0);
            double[] d = Conv.ToD(xyz0);
            N = ids.Length;
            x = new double[N]; y = new double[N]; z = new double[N];
            double m = 0.0;
            for (int i = 0; i < N; i++)
            {
                x[i] = d[3 * i]; y[i] = d[3 * i + 1]; z[i] = d[3 * i + 2];
                double a = Math.Max(Math.Abs(x[i]), Math.Max(Math.Abs(y[i]), Math.Abs(z[i])));
                if (a > m) m = a;
            }
            if (m <= 0) m = 1.0;
            MaxAbs = m;
            Cell = m * 1.0e-4;
            if (Cell <= 0) Cell = 1.0e-6;
            head = new Dictionary<long, int>(N);
            next = new int[N];
            for (int i = 0; i < N; i++)
            {
                long k = Key((long)Math.Floor(x[i] / Cell), (long)Math.Floor(y[i] / Cell),
                             (long)Math.Floor(z[i] / Cell));
                int h;
                next[i] = head.TryGetValue(k, out h) ? h : -1;
                head[k] = i;
            }
        }

        // first nodes (x,y,z interleaved) - used for the unit/scale guess
        public double[] First(int cnt)
        {
            if (cnt > N) cnt = N;
            double[] o = new double[cnt * 3];
            for (int i = 0; i < cnt; i++) { o[3 * i] = x[i]; o[3 * i + 1] = y[i]; o[3 * i + 2] = z[i]; }
            return o;
        }

        public int Miss;

        Dictionary<int, int> idx;
        void BuildIdx()
        {
            if (idx != null) return;
            idx = new Dictionary<int, int>(N);
            for (int i = 0; i < N; i++) idx[ids[i]] = i;
        }

        // how many of the given ids exist in the RST AND sit at the given (scaled) UI position
        public int CheckIds(object ids0, object ui0, double scale, double tol2)
        {
            BuildIdx();
            int[] q = Conv.ToI(ids0);
            double[] ui = Conv.ToD(ui0);
            int ok = 0;
            for (int k = 0; k < q.Length; k++)
            {
                int i;
                if (!idx.TryGetValue(q[k], out i)) continue;
                double ex = x[i] - ui[3 * k] * scale, ey = y[i] - ui[3 * k + 1] * scale,
                       ez = z[i] - ui[3 * k + 2] * scale;
                if (ex * ex + ey * ey + ez * ez <= tol2) ok++;
            }
            return ok;
        }

        // the given ids that exist in the RST (unique, order kept)
        public int[] FilterIds(object ids0)
        {
            BuildIdx();
            int[] q = Conv.ToI(ids0);
            List<int> res = new List<int>(q.Length);
            HashSet<int> seen = new HashSet<int>();
            for (int k = 0; k < q.Length; k++)
                if (idx.ContainsKey(q[k]) && seen.Add(q[k])) res.Add(q[k]);
            return res.ToArray();
        }

        // ui: interleaved x,y,z of the UI nodes.  Returns the unique matched RST ids (first-seen order).
        public int[] Match(object ui0, double scale, double tol2)
        {
            double[] ui = Conv.ToD(ui0);
            int n = ui.Length / 3;
            List<int> res = new List<int>();
            HashSet<int> seen = new HashSet<int>();
            Miss = 0;
            for (int q = 0; q < n; q++)
            {
                double px = ui[3 * q] * scale, py = ui[3 * q + 1] * scale, pz = ui[3 * q + 2] * scale;
                long gx = (long)Math.Floor(px / Cell), gy = (long)Math.Floor(py / Cell),
                     gz = (long)Math.Floor(pz / Cell);
                int best = -1; double bd = double.MaxValue;
                for (int dx = -1; dx <= 1; dx++)
                    for (int dy = -1; dy <= 1; dy++)
                        for (int dz = -1; dz <= 1; dz++)
                        {
                            int h;
                            if (!head.TryGetValue(Key(gx + dx, gy + dy, gz + dz), out h)) continue;
                            for (int i = h; i >= 0; i = next[i])
                            {
                                double ex = x[i] - px, ey = y[i] - py, ez = z[i] - pz;
                                double d2 = ex * ex + ey * ey + ez * ez;
                                if (d2 < bd) { bd = d2; best = i; }
                            }
                        }
                if (best < 0 || bd > tol2) { Miss++; continue; }
                if (seen.Add(ids[best])) res.Add(ids[best]);
            }
            return res.ToArray();
        }
    }
}
'''

# =====================================================================
# NATIVE (C#) ACCELERATOR  - compiled at run time with Mechanical's own .NET compiler
# (same mechanism as the SC03 tool).  Set USE_NATIVE = False to get the pure Python path (v21).
# Any failure falls back to Python automatically.
# =====================================================================
USE_NATIVE = True
_NAT = {"mod": None, "err": "", "th": None}


def _compile_native():
    try:
        clr.AddReference("System")
        from Microsoft.CSharp import CSharpCodeProvider
        from System.CodeDom.Compiler import CompilerParameters
        cp = CompilerParameters()
        cp.GenerateInMemory = True
        cp.GenerateExecutable = False
        cp.CompilerOptions = "/optimize+"
        cp.ReferencedAssemblies.Add("System.dll")
        cp.ReferencedAssemblies.Add("System.Core.dll")
        res = CSharpCodeProvider().CompileAssemblyFromSource(cp, SLF_SRC)
        if res.Errors.HasErrors:
            _NAT["err"] = "; ".join(str(e) for e in list(res.Errors)[:3])
            return
        clr.AddReference(res.CompiledAssembly)
        import SLF
        _NAT["mod"] = SLF
    except Exception as ex:
        _NAT["err"] = str(ex)
        _NAT["mod"] = None


def native_start():
    """Start compiling the C# part in the background (while the wizard windows are open)."""
    if not USE_NATIVE or _NAT["th"] is not None:
        return
    th = threading.Thread(target=_compile_native)
    th.daemon = True
    th.start()
    _NAT["th"] = th


def native():
    """The compiled SLF namespace, or None (-> Python path)."""
    if not USE_NATIVE:
        return None
    native_start()
    _NAT["th"].join()
    return _NAT["mod"]


class FastCoords(object):
    """RST node coordinates kept inside the C# grid (no Python dict of all nodes)."""
    def __init__(self, grid):
        self.grid = grid
        self.n = int(grid.N)

    def __len__(self):
        return self.n

    def __nonzero__(self):
        return self.n > 0
    __bool__ = __nonzero__

    def values(self):
        a = list(self.grid.First(200))
        return [(a[i], a[i + 1], a[i + 2]) for i in range(0, len(a), 3)]


def _coord_field(mesh, log):
    """DPF node-coordinate field (methods 1-3 of build_coords_dict) -> (field, unit)."""
    unit = ""
    try:
        unit = str(mesh.Unit)
    except Exception:
        pass
    tries = []

    def m1():
        op = dpf.Operator("mesh::node_coordinates")
        op.Connect(7, mesh)
        return op.GetOutputAsField(0)

    def m2():
        cop = dpf.operators.mesh.node_coordinates()
        cop.inputs.mesh.Connect(mesh)
        try:
            return cop.outputs.coordinates.GetData()
        except Exception:
            return cop.GetOutputAsField(0)

    def m3():
        return mesh.NodesCoordinatesField
    for nm, fn in (("generic", m1), ("wrapper", m2), ("NodesCoordinatesField", m3)):
        try:
            f = fn()
            if len(f.ScopingIds) > 0:
                try:
                    u2 = str(f.Unit)
                    if u2:
                        unit = u2
                except Exception:
                    pass
                log.append("KOORDINAT (C#): {0}".format(nm))
                return f, unit
        except Exception as e:
            log.append("KOORDINAT (C#): {0} failed -> {1}".format(nm, str(e).split("\n")[0]))
    return None, unit


def build_coords_fast(nat, mesh, log):
    """-> (FastCoords, unit) or (None, unit)."""
    if mesh is None:
        return None, ""
    f, unit = _coord_field(mesh, log)
    if f is None:
        return None, unit
    grid = nat.Grid(f.ScopingIds, f.Data)
    log.append("KOORDINAT (C#): {0} node, cell {1:.3e}".format(int(grid.N), float(grid.Cell)))
    return FastCoords(grid), unit


def _map_ui_native(ns, ui_coords, fc, log, return_detail):
    scale = _detect_ui_scale(ui_coords, fc)
    cell = float(fc.grid.Cell)
    tol = cell * 0.5
    flat = []
    for (x, y, z) in ui_coords.values():
        flat.extend((x, y, z))
    rst_ids = list(fc.grid.Match(flat, scale, tol * tol))
    miss = int(fc.grid.Miss)
    detail = ("UI node: {0}, matched rst node: {1}, unmatched: {2}, "
              "scale(ui->rst): {3}, cell: {4:.3e}  [C#]".format(
                  len(ui_coords), len(rst_ids), miss, scale, cell))
    log.append("NS coordinate match -> " + detail)
    result = rst_ids if rst_ids else None
    if return_detail:
        return result, detail
    return result


_STEP = [""]      # last step name, shown in the error message


def _is_busy(ex):
    t = str(ex).upper()
    return ("800AC472" in t) or ("80010001" in t) or ("8001010A" in t)


def _pause(ms):
    try:
        from System.Threading import Thread
        Thread.Sleep(ms)
        Application.DoEvents()
    except Exception:
        pass


def _put(obj, attr, value, tries=8):
    """setattr on a COM object; retries when Excel answers 'busy'."""
    for i in range(tries):
        try:
            setattr(obj, attr, value)
            return
        except Exception as ex:
            if i == tries - 1 or not _is_busy(ex):
                raise
            _pause(300)


def _safe(warns, what, fn):
    """Run a cosmetic step; a failure is reported as a warning only."""
    try:
        fn()
    except Exception as ex:
        warns.append("{0}: {1}".format(what, str(ex).split("\n")[0]))


def _write_block(ws, k, ds):
    """Write dataset #k as a block. Returns (A, b, r2, warnings)."""
    import System
    warnings = []
    c0 = 1 + k * BLOCK_STRIDE
    B = col_letter(c0 + 1)      # value column  (B)
    E = col_letter(c0 + 4)      # info value col (E)

    def cell(r, c):
        return ws.Cells[r, c]

    def put(r, c, attr, value):
        _put(cell(r, c), attr, value)

    # ---- calculation block A1:B13 (core: values + formulas) -----------
    _STEP[0] = "block {0}: labels".format(k + 1)
    labels = {
        1: "Walker Coefficient",
        2: "Available R Ratio (Total Strain - Test)",
        3: "Demanded R Ratio (Total Strain)",
        5: "Available Max Strain",
        6: "Available Min Strain",
        7: "Available Alt. Strain",
        8: "Analysis Strain Range",
        10: "Calculated Max Strain",
        11: "Calculated Min Strain",
        12: "Calculated Range (Demanded R Ratio)",
        13: "Calculated Cycle",
    }
    for r, t in labels.items():
        put(r, c0, "Value2", t)

    _STEP[0] = "block {0}: inputs + formulas".format(k + 1)
    put(1, c0 + 1, "Value2", float(ds.walker))
    put(2, c0 + 1, "Value2", float(ds.r_ratio))
    put(5, c0 + 1, "Value2", float(ds.max_strain))
    put(6, c0 + 1, "Value2", float(ds.min_strain))

    put(3, c0 + 1, "Formula", "={b}6/{b}5".format(b=B))
    put(7, c0 + 1, "Formula", "=({b}5-{b}6)/2".format(b=B))
    put(8, c0 + 1, "Formula", "={b}5-{b}6".format(b=B))
    put(10, c0 + 1, "Formula",
        "=(({b}7*(2/(1-{b}3)))*((1-{b}3)^{b}1))/((1-{b}2)^{b}1)".format(b=B))
    put(11, c0 + 1, "Formula", "={b}2*{b}10".format(b=B))
    put(12, c0 + 1, "Formula", "={b}10-{b}11".format(b=B))
    put(13, c0 + 1, "Formula", "={e}5*(ABS({b}12)^{e}6)".format(b=B, e=E))

    # ---- info + fit results (D:E) --------------------------------------
    _STEP[0] = "block {0}: info + fit".format(k + 1)
    for r, t in ((1, "Temperature"), (2, "Serie"), (3, "R")):
        put(r, c0 + 3, "Value2", t)
    put(1, c0 + 4, "Value2", num_or_text(ds.temp))
    put(2, c0 + 4, "Value2", num_or_text(ds.serie))
    put(3, c0 + 4, "Formula", "={b}2".format(b=B))

    xs = [x for x, y in ds.rows]
    ys = [y for x, y in ds.rows]
    A, b, r2 = power_fit(xs, ys)

    put(5, c0 + 3, "Value2", "Trendline Coefficient")
    put(6, c0 + 3, "Value2", "Trendline Exponent")
    put(7, c0 + 3, "Value2", "R-squared (fit quality)")
    put(5, c0 + 4, "Value2", A)
    put(6, c0 + 4, "Value2", b)
    put(7, c0 + 4, "Value2", r2)
    put(8, c0 + 3, "Value2", "Trendline Equation")
    put(8, c0 + 4, "Value2", "y = {0}x^{1}".format(trim_num(A), trim_num(b)))

    # ---- data table D9:E.. -------------------------------------------
    _STEP[0] = "block {0}: data table".format(k + 1)
    put(DATA_ROW0 - 1, c0 + 3, "Value2", "Total Strain")
    put(DATA_ROW0 - 1, c0 + 4, "Value2", "Cycle")
    n = len(ds.rows)
    arr = System.Array.CreateInstance(System.Object, n, 2)
    for i, (x, y) in enumerate(ds.rows):
        arr[i, 0] = float(x)
        arr[i, 1] = float(y)
    r_last = DATA_ROW0 + n - 1
    _put(ws.Range(cell(DATA_ROW0, c0 + 3), cell(r_last, c0 + 4)), "Value2", arr)

    # ---- cosmetics (failure -> warning only) ---------------------------
    _STEP[0] = "block {0}: formatting".format(k + 1)

    def _widths():
        for off, w in ((0, 38), (1, 18), (2, 3), (3, 24), (4, 40), (5, 3)):
            _put(ws.Range(cell(1, c0 + off), cell(1, c0 + off)).EntireColumn,
                 "ColumnWidth", w)

    def _numfmt():
        _put(ws.Range(cell(1, c0 + 1), cell(13, c0 + 1)), "NumberFormat", "General")
        _put(cell(5, c0 + 4), "NumberFormat", num_fmt_auto(A))
        _put(cell(6, c0 + 4), "NumberFormat", num_fmt_auto(b))
        _put(cell(7, c0 + 4), "NumberFormat", num_fmt_auto(r2))
        _put(ws.Range(cell(DATA_ROW0, c0 + 3), cell(r_last, c0 + 4)),
             "NumberFormat", "General")

    def _borders():
        for a1, a2 in (((1, c0), (13, c0 + 1)),
                       ((1, c0 + 3), (3, c0 + 4)),
                       ((5, c0 + 3), (8, c0 + 4))):
            _put(ws.Range(cell(*a1), cell(*a2)).Borders, "LineStyle", 1)

    def _fills():
        for r in (1, 2, 5, 6):                      # input cells: light blue
            _put(cell(r, c0 + 1).Interior, "Color", rgb(221, 235, 247))
        for r in (1, 2, 3):                         # info labels: yellow
            _put(cell(r, c0 + 3).Interior, "Color", rgb(255, 255, 0))
            _put(cell(r, c0 + 3).Font, "Bold", True)
        _put(cell(8, c0 + 4), "HorizontalAlignment", -4131)   # left
        hdr = ws.Range(cell(DATA_ROW0 - 1, c0 + 3), cell(DATA_ROW0 - 1, c0 + 4))
        _put(hdr.Font, "Bold", True)
        _put(hdr.Interior, "Color", rgb(217, 217, 217))

    _safe(warnings, "column widths", _widths)
    _safe(warnings, "number formats", _numfmt)
    _safe(warnings, "borders", _borders)
    _safe(warnings, "fills/fonts", _fills)

    # ---- chart ---------------------------------------------------------
    _STEP[0] = "block {0}: chart".format(k + 1)
    try:
        left = cell(1, c0 + 6).Left
        top  = cell(1, c0 + 6).Top
        co = ws.ChartObjects().Add(left, top, 480, 330)
        ch = co.Chart
        _put(ch, "ChartType", 74)                 # xlXYScatterLines (markers + line)
        s = ch.SeriesCollection().NewSeries()
        _put(s, "XValues", ws.Range(cell(DATA_ROW0, c0 + 3), cell(r_last, c0 + 3)))
        _put(s, "Values",  ws.Range(cell(DATA_ROW0, c0 + 4), cell(r_last, c0 + 4)))
        _put(s, "Name", "{0} / {1}".format(ds.temp, ds.serie))
        try:
            _put(s, "MarkerStyle", 8); _put(s, "MarkerSize", 6)   # circle
        except Exception:
            pass
        _put(ch, "HasLegend", False)
        _put(ch, "HasTitle", True)
        _put(ch.ChartTitle, "Text", "Temp: {0} | Serie: {1} | R: {2:g}".format(
            ds.temp, ds.serie, ds.r_ratio))
        for axis_id, title in ((1, "Total Strain"), (2, "Cycle")):
            ax = ch.Axes(axis_id)
            _put(ax, "HasTitle", True)
            _put(ax.AxisTitle, "Text", title)
            _put(ax, "HasMajorGridlines", True)
        _STEP[0] = "block {0}: trendline".format(k + 1)
        try:
            tl = s.Trendlines().Add(4)            # xlPower
            _put(tl, "DisplayEquation", True)
            _put(tl, "DisplayRSquared", False)
            try:
                _put(tl.DataLabel, "NumberFormat", "0.###############")   # up to 15 decimals
                _put(tl.DataLabel.Font, "Size", 9)
            except Exception as ex2:
                warnings.append("trendline label format: " + str(ex2).split("\n")[0])
        except Exception as ex1:
            warnings.append("trendline: " + str(ex1).split("\n")[0])
    except Exception as ex:
        warnings.append("chart: " + str(ex).split("\n")[0])

    return A, b, r2, warnings


def build_excel(datasets, progress=None, node_table=None):
    """Create a new Excel workbook with one block per dataset.
    Excel is built hidden and shown at the end (avoids 'Excel busy' errors).
    Returns list of (dataset, A, b, r2, calc_dict, warnings)."""
    import System
    _STEP[0] = "starting Excel"
    excel_type = System.Type.GetTypeFromProgID("Excel.Application")
    if excel_type is None:
        raise Exception("Excel is not installed (ProgID Excel.Application not found).")
    app = System.Activator.CreateInstance(excel_type)
    ok = False
    try:
        try:
            app.Visible = False
            app.DisplayAlerts = False
        except Exception:
            pass
        # wait until Excel is ready (max ~10 s)
        for i in range(50):
            try:
                if bool(app.Ready):
                    break
            except Exception:
                break
            _pause(200)

        _STEP[0] = "creating workbook"
        wb = None
        for i in range(8):
            try:
                wb = app.Workbooks.Add()
                break
            except Exception as ex:
                if i == 7 or not _is_busy(ex):
                    raise
                _pause(400)
        ws = wb.Sheets[1]
        try:
            ws.Name = SHEET_NAME
        except Exception:
            pass

        out = []
        for k, ds in enumerate(datasets):
            if progress:
                progress("Writing dataset {0} / {1} ...".format(k + 1, len(datasets)))
            A, b, r2, warns = _write_block(ws, k, ds)
            note = getattr(ds, "note", None)
            if note:
                c0 = 1 + k * BLOCK_STRIDE
                _safe(warns, "note", lambda: _put(ws.Cells[4, c0 + 3], "Value2", note))
            out.append((ds, A, b, r2, calc_block(ds, A, b), warns))

        if node_table:
            _STEP[0] = "node results sheet"
            _write_node_sheets(app, wb, node_table, progress)

        _STEP[0] = "showing Excel"
        if progress:
            progress("Showing Excel ...")
        try:
            app.Calculate()
        except Exception:
            pass
        try:
            app.DisplayAlerts = True
        except Exception:
            pass
        try:
            app.UserControl = True
        except Exception:
            pass
        _put(app, "Visible", True)
        try:
            ws.Activate()
        except Exception:
            pass
        ok = True
        return out
    finally:
        if not ok:                      # do not leave a hidden Excel behind
            try:
                app.Quit()
            except Exception:
                pass


# =====================================================================
# STEP 1 WINDOW - Excel inputs (column B), one per row


class WaitForm(Form):
    def __init__(self):
        self.Text            = "Strain-Life"
        self.StartPosition   = FormStartPosition.CenterScreen
        self.FormBorderStyle = FormBorderStyle.FixedDialog
        self.ControlBox      = False
        self.MaximizeBox     = False; self.MinimizeBox = False
        self.ClientSize      = Size(380, 80); self.BackColor = Color.White
        self.TopMost         = True
        self._lbl = Label()
        self._lbl.Text = "Creating Excel, please wait ..."
        self._lbl.Location = Point(20, 28); self._lbl.Size = Size(340, LBL_H)
        self._lbl.Font = HDR_FONT
        self.Controls.Add(self._lbl)

    def update(self, text):
        self._lbl.Text = text
        self.Refresh(); Application.DoEvents()


# =====================================================================

# =====================================================================
# STRAIN-LIFE LOGIC  (pure python - unit tested)
# =====================================================================
class TempFit(object):
    """Everything needed to get a node cycle at one given temperature."""
    def __init__(self, temp, walker, r_ratio, rows):
        self.temp = temp
        self.walker = walker
        self.r_ratio = r_ratio
        self.rows = rows
        xs = [r[0] for r in rows]; ys = [r[1] for r in rows]
        self.A, self.b, self.r2 = power_fit(xs, ys)


def node_cycle(fit, smax, smin, cap):
    """Calculated Cycle of one node at the temperature of `fit`.
    Same formulas as the sheet: B3=B6/B5, B7=(B5-B6)/2, B10=..., B11=B2*B10,
    B12=B10-B11, Cycle=A*ABS(B12)^aaa.  Infinite / undefined life -> cap."""
    try:
        if smax < smin:
            smax, smin = smin, smax
        if smax <= 0.0:                 # compression only: the larger magnitude is used as 'max'
            smax, smin = smin, smax
        if smax == 0.0:
            return cap
        B1 = fit.walker; B2 = fit.r_ratio
        B3 = smin / smax
        B7 = (smax - smin) / 2.0
        if B3 == 1.0 or B7 == 0.0:
            return cap
        base = 1.0 - B2
        if base <= 0.0:
            return cap
        B10 = ((B7 * (2.0 / (1.0 - B3))) * ((1.0 - B3) ** B1)) / (base ** B1)
        B11 = B2 * B10
        B12 = B10 - B11
        if B12 == 0.0 or abs(B12) < 1e-300:
            return cap
        c = fit.A * (abs(B12) ** fit.b)
    except (ZeroDivisionError, OverflowError, ValueError):
        return cap
    if c != c or c > cap:           # NaN or above the limit
        return cap
    return max(c, 0.0)


def interp_cycle(temps, cycles, t, cap):
    """Linear interpolation of cycles(temps) at t.  Outside the range: linear
    extrapolation with the nearest two points.  One point: that value.
    temps must be sorted ascending.  Result clamped to [0, cap]."""
    n = len(temps)
    if n == 1:
        return min(max(cycles[0], 0.0), cap)
    if t <= temps[0]:
        i = 0
    elif t >= temps[-1]:
        i = n - 2
    else:
        i = 0
        while i < n - 2 and t > temps[i + 1]:
            i += 1
    t0 = temps[i]; t1 = temps[i + 1]
    c0 = cycles[i]; c1 = cycles[i + 1]
    c = c0 + (c1 - c0) * (t - t0) / (t1 - t0)
    return min(max(c, 0.0), cap)


def compute_nodes(fits, node_strain, node_tmax, cap):
    """fits: TempFit list.  node_strain {nid: (smax, smin)}, node_tmax {nid: T}.
    Returns (rows, temps) ; rows = [(nid, smax, smin, tmax, [cycle@each temp], final)]
    sorted by final cycle ascending."""
    fits = sorted(fits, key=lambda f: f.temp)
    temps = [f.temp for f in fits]
    rows = []
    for nid, (smax, smin) in node_strain.items():
        if len(fits) > 1 and nid not in node_tmax:
            continue
        tmax = node_tmax.get(nid, temps[0])
        cyc = [node_cycle(f, smax, smin, cap) for f in fits]
        fin = interp_cycle(temps, cyc, tmax, cap)
        rows.append((nid, smax, smin, tmax, cyc, fin))
    rows.sort(key=lambda r: (r[5], r[0]))
    return rows, temps


def fmt_cycle(v):
    return "{0:.6g}".format(v)


def ascii_tag(name, maxlen=25):
    s = "".join(c if (c.isalnum() and ord(c) < 128) else "_" for c in safe_str(name))
    return s[:maxlen]


def _pack_values(node_vals):
    """ids (int32) + values (float64) -> compressed base64 text (small and fast to parse)."""
    import array, base64
    ids = sorted(int(k) for k in node_vals)
    a_ids = array.array("i", ids)
    vals = []
    for k in ids:
        v = float(node_vals[k])
        if v != v or v in (float("inf"), float("-inf")):
            v = 1e10
        vals.append(v)
    a_val = array.array("d", vals)
    ts = getattr(a_ids, "tostring", None) or a_ids.tobytes
    tv = getattr(a_val, "tostring", None) or a_val.tobytes
    blob = ts() + tv()
    mode = "R"
    try:
        import zlib
        blob = zlib.compress(blob, 6)
        mode = "Z"
    except Exception:
        pass
    txt = base64.b64encode(blob)
    if not isinstance(txt, str):
        txt = txt.decode("ascii")
    return mode, len(ids), txt


def build_dpf_code(node_vals, result_name):
    """Python Result script.  The node values are embedded as ONE compressed text block
    (ids + values), so Mechanical does not have to parse thousands of literal lines."""
    mode, n, txt = _pack_values(node_vals)
    chunk = 8000
    lines = []
    for i in range(0, len(txt), chunk):
        lines.append("    _p.append('{0}')".format(txt[i:i + chunk]))
    wf_key = "strainlife_" + ascii_tag(result_name, 45)
    code = [
        "# Strain-Life Cycle - " + result_name,
        "def post_started(sender, analysis):  # Do not change this line",
        "    define_dpf_workflow(analysis)",
        "def define_dpf_workflow(analysis):",
        "    import mech_dpf, base64, array",
        "    import Ans.DataProcessing as dpf",
        "    mech_dpf.setExtAPI(ExtAPI)",
        "    _p = []",
        "\n".join(lines),
        "    blob = base64.b64decode(''.join(_p))",
        "    if '" + mode + "' == 'Z':",
        "        import zlib",
        "        blob = zlib.decompress(blob)",
        "    n = " + str(n),
        "    a_ids = array.array('i'); a_val = array.array('d')",
        "    (getattr(a_ids, 'fromstring', None) or a_ids.frombytes)(blob[:4 * n])",
        "    (getattr(a_val, 'fromstring', None) or a_val.frombytes)(blob[4 * n:])",
        "    node_ids = [int(x) for x in a_ids]",
        "    node_vals = [float(x) for x in a_val]",
        "    scoping = dpf.Scoping()",
        "    scoping.Ids = node_ids",
        "    scoping.Location = 'Nodal'",
        "    field = dpf.Field()",
        "    field.Location = 'Nodal'",
        "    field.Scoping = scoping",
        "    field.Data = node_vals",
        "    fc = dpf.FieldsContainer()",
        "    fc.Labels = ['time']",
        "    ld = dict(); ld['time'] = 1",
        "    fc.Add(field, ld)",
        "    fwd = dpf.operators.utility.forward()",
        "    fwd.inputs.any.Connect(fc)",
        "    wf = dpf.Workflow()",
        "    wf.Add(fwd)",
        "    wf.SetOutputContour(fwd)",
        "    wf.Record('" + wf_key + "', True)",
        "    this.WorkflowId = wf.GetRecordedId()",
    ]
    return "\n".join(code)


# =====================================================================
# STRAIN / TEMPERATURE FROM THE RST  (DPF)
# =====================================================================
# Equivalent Total Strain candidates (tested in order).  Names from the DPF operator
# list: wrapper result.total_strain_eqv (= operator "EL_EQV"); older Mechanical DPF has
# no wrapper, but the generic operator name "EL_EQV" may still work.
TOTAL_WRAPPERS = ["total_strain_eqv"]
TOTAL_GENERICS = ["EL_EQV"]
# last resort: elastic eqv + plastic eqv (approximation, see log)
STRAIN_REQUIRED = "elastic_strain_eqv"
STRAIN_OPTIONAL = ["plastic_strain_eqv"]


def _node_scoping(node_set):
    """Nodal scoping of the wanted nodes: DPF then returns only these nodes (much faster)."""
    try:
        sc = dpf.Scoping()
        sc.Ids = node_set if isinstance(node_set, list) else sorted(node_set)   # a list must already be sorted
        try:
            sc.Location = "Nodal"
        except Exception:
            pass
        return sc
    except Exception:
        return None


def _fc_fields(fc, node_id_set):
    """fields container -> list of {nid: value}, one dict per field (first component)."""
    res = []
    for fi in range(fc_count(fc)):
        field = fc_get_field(fc, fi)
        ids = list(field.ScopingIds)
        data = list(field.Data)
        try:
            comp = int(field.ComponentCount)
        except Exception:
            comp = 1
        d = {}
        for k in range(len(ids)):
            nid = ids[k]
            if node_id_set is None or nid in node_id_set:
                d[nid] = data[k * comp]
        res.append(d)
    return res


def _fc_raw(fc):
    """fields container -> [(ScopingIds, Data, comp)] without any Python loop over the values."""
    out = []
    for fi in range(fc_count(fc)):
        field = fc_get_field(fc, fi)
        try:
            comp = int(field.ComponentCount)
        except Exception:
            comp = 1
        out.append((field.ScopingIds, field.Data, comp))
    return out


def _nonempty_raw(raw):
    for ids, data, comp in raw:
        if len(ids) > 0:
            return True
    return False


def _nonempty(fields):
    for f in fields:
        if len(f) > 0:
            return True
    return False


_RUN_MESH = [None]       # the model mesh, set in run_calculation (operators then skip loading it again)
PASS_MESH = True


def _run_wrapper(name, ds, set_ids, node_id_set, scoping, raw=False):
    if PASS_MESH and _RUN_MESH[0] is not None:
        try:
            return _run_wrapper2(name, ds, set_ids, node_id_set, scoping, raw, _RUN_MESH[0])
        except Exception:
            pass
    return _run_wrapper2(name, ds, set_ids, node_id_set, scoping, raw, None)


def _run_wrapper2(name, ds, set_ids, node_id_set, scoping, raw, mesh):
    op = getattr(dpf.operators.result, name)()
    op.inputs.data_sources.Connect(ds)
    if mesh is not None:
        op.inputs.mesh.Connect(mesh)
    op.inputs.time_scoping.Connect(list(set_ids))
    if scoping is not None:
        try:
            op.inputs.mesh_scoping.Connect(scoping)
        except Exception:
            pass
    try:
        op.inputs.requested_location.Connect("Nodal")
    except Exception:
        pass
    fc = op.outputs.fields_container.GetData()
    if raw:
        return _fc_raw(fc)
    return _fc_fields(fc, node_id_set)


def _run_generic(name, ds, set_ids, node_id_set, scoping, raw=False):
    op = dpf.Operator(name)
    op.Connect(4, ds)
    tsc = dpf.Scoping()
    tsc.Ids = list(set_ids)
    op.Connect(0, tsc)
    if scoping is not None:
        try:
            op.Connect(1, scoping)
        except Exception:
            pass
    try:
        op.Connect(9, "Nodal")
    except Exception:
        pass
    fc = op.GetOutputAsFieldsContainer(0)
    if raw:
        return _fc_raw(fc)
    return _fc_fields(fc, node_id_set)


def read_fields(kind, name, ds, set_ids, node_id_set, scoping, raw=False):
    """One DPF call for ALL requested sets -> list of {nid: value} (one per field),
    or with raw=True a list of (ScopingIds, Data, comp).
    Falls back to an unscoped call when the node scoping gives nothing."""
    run = _run_wrapper if kind == "wrapper" else _run_generic
    full = (lambda r: _nonempty_raw(r)) if raw else _nonempty
    res = None
    if scoping is not None:
        try:
            res = run(name, ds, set_ids, node_id_set, scoping, raw)
        except Exception:
            res = None
    if res is None or not full(res):
        res = run(name, ds, set_ids, node_id_set, None, raw)
    return res


PROBE_PARTS = False


def detect_strain_method(ds, set_id, node_id_set, scoping, log):
    """Returns ('wrapper'|'generic', name) for a true Equivalent Total Strain operator,
    or ('sum', [elastic, plastic...]) as a fallback."""
    cands = [("wrapper", n) for n in TOTAL_WRAPPERS] + [("generic", n) for n in TOTAL_GENERICS]
    for kind, nm in cands:
        try:
            if kind == "wrapper" and not hasattr(dpf.operators.result, nm):
                log.append("STRAIN: result.{0} not available".format(nm))
                continue
            v = read_fields(kind, nm, ds, [set_id], node_id_set, scoping)
            if _nonempty(v):
                log.append("STRAIN: Equivalent Total Strain = {0} '{1}'".format(kind, nm))
                return (kind, nm)
            log.append("STRAIN: {0} '{1}' returned no node".format(kind, nm))
        except Exception as e:
            log.append("STRAIN: {0} '{1}' failed -> {2}".format(kind, nm, str(e).split("\n")[0]))
    parts = [STRAIN_REQUIRED]
    if PROBE_PARTS:
        v = read_fields("wrapper", STRAIN_REQUIRED, ds, [set_id], node_id_set, scoping)
        if not _nonempty(v):
            raise Exception("result.{0} returned no node.".format(STRAIN_REQUIRED))
        for nm in STRAIN_OPTIONAL:
            try:
                if _nonempty(read_fields("wrapper", nm, ds, [set_id], node_id_set, scoping)):
                    parts.append(nm)
            except Exception:
                pass
    else:      # the real read skips an empty / missing part anyway -> no extra (slow) probe reads
        for nm in STRAIN_OPTIONAL:
            if hasattr(dpf.operators.result, nm):
                parts.append(nm)
    log.append("STRAIN: FALLBACK (approximation) = " + " + ".join(parts))
    return ("sum", parts)


PROBE_NODES = 200


def _detect_method_fast(ds, set_id, node_set, log):
    """Operator detection on a tiny node scoping (the answer does not depend on the node count);
    the full-size read used to cost ~25 s on a large model."""
    try:
        probe = set(sorted(node_set)[:PROBE_NODES])
        m = detect_strain_method(ds, set_id, probe, _node_scoping(probe), log)
        log.append("STRAIN: detected on {0} probe nodes".format(len(probe)))
        return m
    except Exception as ex:
        log.append("STRAIN: probe detection failed -> {0}; full detection".format(safe_str(ex).split("\n")[0]))
        return detect_strain_method(ds, set_id, node_set, _node_scoping(node_set), log)


def read_strain_fields(method, ds, set_ids, node_id_set, scoping):
    """All requested sets in one call per operator -> list of {nid: strain}."""
    kind, what = method
    if kind != "sum":
        return read_fields(kind, what, ds, set_ids, node_id_set, scoping)
    parts = []
    for nm in what:
        try:
            parts.append(read_fields("wrapper", nm, ds, set_ids, node_id_set, scoping))
        except Exception:
            if nm == STRAIN_REQUIRED:
                raise
    out = []
    for i, base in enumerate(parts[0]):
        tot = dict(base)
        for p in parts[1:]:
            if i < len(p):
                for nid, v in p[i].items():
                    tot[nid] = tot.get(nid, 0.0) + v
        out.append(tot)
    return out


# ---------------------------------------------------------------------
# SIGNED equivalent total strain:  sign(EPTO1 + EPTO3) * EPTOEQV
# EPTO1 / EPTO3 = max / min principal value of the total mechanical strain tensor
# (elastic + plastic, thermal excluded - same as EPTO).  The equivalent value itself is unchanged.
# ---------------------------------------------------------------------
SIGNED_STRAIN = True
SIGN_TOL = 1e-6            # |EPTO1+EPTO3| <= SIGN_TOL * max(|EPTO1|,|EPTO3|)  -> sign +1 (numerical noise)
_TWO_PI_3 = 2.0 * math.pi / 3.0


def principals(exx, eyy, ezz, exy, eyz, exz):
    """Eigenvalues of a symmetric 3x3 tensor -> (e1 >= e2 >= e3)."""
    p1 = exy * exy + eyz * eyz + exz * exz
    q = (exx + eyy + ezz) / 3.0
    if p1 <= 0.0:
        e = sorted([exx, eyy, ezz], reverse=True)
        return e[0], e[1], e[2]
    a = exx - q; b = eyy - q; c = ezz - q
    p = math.sqrt((a * a + b * b + c * c + 2.0 * p1) / 6.0)
    det = (a * (b * c - eyz * eyz) - exy * (exy * c - eyz * exz) + exz * (exy * eyz - b * exz)) / (p * p * p)
    r = max(-1.0, min(1.0, det / 2.0))
    phi = math.acos(r) / 3.0
    e1 = q + 2.0 * p * math.cos(phi)
    e3 = q + 2.0 * p * math.cos(phi + _TWO_PI_3)
    return e1, 3.0 * q - e1 - e3, e3


def strain_sign(e1, e3):
    sm = e1 + e3
    sc = max(abs(e1), abs(e3))
    if sc > 0.0 and sm < 0.0 and abs(sm) > SIGN_TOL * sc:
        return -1.0
    return 1.0


def _tensor_fields(ds, set_ids, node_set, scoping, log):
    """[ {nid: [exx,eyy,ezz,exy,eyz,exz]} per set ] = elastic + plastic strain (thermal excluded)."""
    out = None
    for nm in ("elastic_strain", "plastic_strain"):
        try:
            if not hasattr(dpf.operators.result, nm):
                if nm == "elastic_strain":
                    raise Exception("result.elastic_strain not available")
                continue
            raw = read_fields("wrapper", nm, ds, set_ids, None, scoping, raw=True)
            if not _nonempty_raw(raw):
                if nm == "elastic_strain":
                    raise Exception("result.elastic_strain returned no node")
                log.append("SIGN: {0} is empty (no plasticity)".format(nm))
                continue
        except Exception as ex:
            if nm == "elastic_strain":
                raise
            log.append("SIGN: {0} not used -> {1}".format(nm, str(ex).split("\n")[0]))
            continue
        cur = []
        for ids, data, comp in raw:
            ids = list(ids); data = list(data)
            if comp < 6:
                raise Exception("{0}: {1} component(s), 6 expected".format(nm, comp))
            d = {}
            for k in range(len(ids)):
                nid = ids[k]
                if nid in node_set:
                    o = k * comp
                    d[nid] = [data[o], data[o + 1], data[o + 2], data[o + 3], data[o + 4], data[o + 5]]
            cur.append(d)
        if out is None:
            out = cur
        else:
            for i in range(min(len(out), len(cur))):
                for nid, v in cur[i].items():
                    o = out[i].get(nid)
                    if o is not None:
                        out[i][nid] = [o[j] + v[j] for j in range(6)]
        log.append("SIGN: tensor {0} read ({1} set(s))".format(nm, len(cur)))
    return out


def _detect_shear_factor(eqv, ten, log):
    """DPF shear may be tensorial (e_xy) or engineering (gamma = 2 e_xy).  For elastic strain
    eqv = sqrt(0.5*((e1-e2)^2+(e2-e3)^2+(e3-e1)^2)) / (1+nu) -> the ratio is ~constant only for the
    correct interpretation.  Returns 1.0 (tensorial) or 0.5 (engineering -> convert)."""
    vmax = max(list(eqv.values()) or [0.0])
    nodes = [n for n, v in eqv.items() if v > 1e-3 * vmax and n in ten]
    if len(nodes) > 3000:
        step = len(nodes) // 3000 + 1
        nodes = nodes[::step]
    res = {}
    for f in (1.0, 0.5):
        rs = []
        for n in nodes:
            c = ten[n]
            e1, e2, e3 = principals(c[0], c[1], c[2], c[3] * f, c[4] * f, c[5] * f)
            dev = math.sqrt(0.5 * ((e1 - e2) ** 2 + (e2 - e3) ** 2 + (e3 - e1) ** 2))
            if dev > 0.0:
                rs.append(eqv[n] / dev)
        if len(rs) >= 3:
            m = sum(rs) / len(rs)
            sd = math.sqrt(sum((x - m) ** 2 for x in rs) / len(rs))
            res[f] = (sd / m if m > 0 else 9e9, m)
    if not res:
        log.append("SIGN: shear convention could not be checked -> tensorial")
        return 1.0
    best = min(res, key=lambda k: res[k][0])
    for f in sorted(res, reverse=True):
        log.append("SIGN: shear factor {0}: eqv/dev ratio mean {1:.4f} (nu={2:.3f}) spread {3:.3g}".format(
            f, res[f][1], (1.0 / res[f][1] - 1.0) if res[f][1] > 0 else 0.0, res[f][0]))
    log.append("SIGN: shear = {0}".format("tensorial" if best == 1.0 else "engineering (halved)"))
    return best


def apply_signs(fields, ds, set_ids, node_set, scoping, log):
    """fields: list of {nid: equivalent strain} (one per set) -> same, multiplied by sign(EPTO1+EPTO3)."""
    ten = _tensor_fields(ds, set_ids, node_set, scoping, log)
    if not ten or len(ten) != len(fields):
        raise Exception("Signed strain: tensor strain sets ({0}) do not match equivalent strain sets ({1})."
                        .format(0 if not ten else len(ten), len(fields)))
    f = 1.0
    for i in range(len(fields)):
        if len(fields[i]) > 0 and len(ten[i]) > 0:
            f = _detect_shear_factor(fields[i], ten[i], log)
            break
    out = []
    neg = 0; tot = 0; sample = None
    for i, vals in enumerate(fields):
        t = ten[i]
        d = {}
        for nid, v in vals.items():
            c = t.get(nid)
            s = 1.0
            if c is not None:
                e1, e2, e3 = principals(c[0], c[1], c[2], c[3] * f, c[4] * f, c[5] * f)
                s = strain_sign(e1, e3)
                if sample is None or nid < sample[0]:
                    sample = (nid, i, e1, e3, v, s)
            d[nid] = s * v
            tot += 1
            if s < 0:
                neg += 1
        out.append(d)
    log.append("SIGN: {0} of {1} node values are negative".format(neg, tot))
    if sample:
        log.append("SIGN sample node {0} (set #{1}): EPTO1={2:.6g} EPTO3={3:.6g} EQV={4:.6g} sign={5:+.0f} "
                   "-> signed {6:.6g}".format(sample[0], sample[1] + 1, sample[2], sample[3], sample[4],
                                               sample[5], sample[4] * sample[5]))
    return out


STEP_ANALYSIS = [None]      # analysis whose Analysis Settings give the load step end times


def analysis_step_end_times(analysis):
    """Load step end times from Analysis Settings (Number Of Steps / Step End Time) or None."""
    if analysis is None:
        return None
    st = None
    old = None
    try:
        st = analysis.AnalysisSettings
        n = int(st.NumberOfSteps)
        try:
            old = int(st.CurrentStepNumber)
        except Exception:
            old = None
        out = []
        for i in range(1, n + 1):
            st.CurrentStepNumber = i
            out.append(float(st.StepEndTime.Value))
        return out
    except Exception:
        return None
    finally:
        try:
            if st is not None and old is not None:
                st.CurrentStepNumber = old
        except Exception:
            pass


def load_step_sets(dpf_model, analysis=None):
    """[(load_step, set_id, time)] - time 0 excluded, LAST set of each load step (substeps never listed).
    If DPF cannot tell which sets belong to which load step (every set looks like its own step), the
    load step end times of the analysis (Analysis Settings) are used to pick the sets."""
    info = [(ls, sid, t) for ls, sid, t in get_load_step_info(dpf_model) if t > 0.0]
    try:
        n_sets = int(dpf_model.TimeFreqSupport.NumberSets)
    except Exception:
        n_sets = len(info)
    an = analysis if analysis is not None else STEP_ANALYSIS[0]
    if len(info) > 1 and len(info) >= n_sets - 1 and an is not None:
        ends = analysis_step_end_times(an)
        if ends:
            res = []
            ok = True
            for i, te in enumerate(ends):
                best = None
                for ls, sid, t in info:
                    d = abs(t - te)
                    if best is None or d < best[0]:
                        best = (d, sid, t)
                if best is None or best[0] > 1e-6 + 1e-4 * abs(te):
                    ok = False
                    break
                res.append((i + 1, best[1], best[2]))
            if ok and res and len(res) < len(info):
                return res
    return info


def read_node_extremes(ds, dpf_model, mesh, node_ids, log, rst_path,
                       progress=None, method=None, set_ids=None):
    """Returns (node_strain {nid:(max,min)}, node_tmax {nid:T}, method).
    set_ids: result sets to use (default: last set of every load step, time 0 excluded)."""
    node_set = set(node_ids)
    scoping = _node_scoping(node_set)
    steps = load_step_sets(dpf_model)
    if set_ids is None:
        set_ids = [sid for ls, sid, t in steps]
    set_ids = list(set_ids)
    if not set_ids:
        raise Exception("No load step selected.")
    log.append("Sets read: " + ", ".join(str(s) for s in set_ids))
    if method is None:
        if progress:
            progress("Strain: detecting the result operator ...")
        method = _detect_method_fast(ds, set_ids[0], node_set, log)
    if progress:
        progress("Strain: reading {0} set(s) ...".format(len(set_ids)))
    fields = read_strain_fields(method, ds, set_ids, node_set, scoping)
    if SIGNED_STRAIN:
        if progress:
            progress("Strain: signing (principal strains) ...")
        fields = apply_signs(fields, ds, set_ids, node_set, scoping, log)
    smax = {}; smin = {}
    for vals in fields:
        for nid, v in vals.items():
            if nid not in smax or v > smax[nid]:
                smax[nid] = v
            if nid not in smin or v < smin[nid]:
                smin[nid] = v
    log.append("Strain: {0} field(s), {1} node".format(len(fields), len(smax)))
    node_strain = dict((n, (smax[n], smin[n])) for n in smax)

    if progress:
        progress("Temperature: reading {0} set(s) ...".format(len(set_ids)))
    tmax = get_temp_max_map(ds, mesh, set_ids, node_set, scoping, log, is_thermal_file(rst_path))
    log.append("Max temperature: {0} node".format(len(tmax)))
    return node_strain, tmax, method


def _temp_fc(ds, set_ids, sc, thermal):
    if PASS_MESH and _RUN_MESH[0] is not None:
        try:
            return _temp_fc2(ds, set_ids, sc, thermal, _RUN_MESH[0])
        except Exception:
            pass
    return _temp_fc2(ds, set_ids, sc, thermal, None)


def _temp_fc2(ds, set_ids, sc, thermal, mesh):
    op = _make_temp_op(thermal)
    op.inputs.data_sources.Connect(ds)
    if mesh is not None:
        op.inputs.mesh.Connect(mesh)
    op.inputs.time_scoping.Connect(list(set_ids))
    if sc is not None:
        try:
            op.inputs.mesh_scoping.Connect(sc)
        except Exception:
            pass
    try:
        op.inputs.requested_location.Connect("Nodal")
    except Exception:
        pass
    return op.outputs.fields_container.GetData()


def get_temp_max_map(ds, mesh, set_ids, node_set, scoping, log, thermal):
    """Max nodal temperature over all given sets, one DPF call."""
    for sc in ([scoping, None] if scoping is not None else [None]):
        try:
            fields = _fc_fields(_temp_fc(ds, set_ids, sc, thermal), node_set)
            out = {}
            for f in fields:
                for nid, v in f.items():
                    if nid not in out or v > out[nid]:
                        out[nid] = v
            if out:
                return out
        except Exception as e:
            log.append("TEMP multi-set read failed -> {0}".format(str(e).split("\n")[0]))
    out = {}      # fallback: one set at a time (old method)
    for sid in set_ids:
        tm = get_temp_node_map(ds, mesh, sid, node_set, log, thermal)
        for nid, v in tm.items():
            if nid not in out or v > out[nid]:
                out[nid] = v
    return out


def _signed_strain_native(acc, method, ds, set_ids, scoping, log):
    """Signed equivalent total strain accumulated in C#: raw DPF arrays, no Python loop over values.
    Returns False when it cannot be used (the Python path then does the work)."""
    t0 = time.time()
    kind, what = method
    names = list(what) if kind == "sum" else [what]
    k_eq = "wrapper" if kind == "sum" else kind
    eq_raws = []
    for nm in names:
        try:
            r = read_fields(k_eq, nm, ds, set_ids, None, scoping, raw=True)
            if _nonempty_raw(r):
                eq_raws.append(r)
        except Exception as ex:
            if kind != "sum" or nm == STRAIN_REQUIRED:
                log.append("SIGN (C#): {0} failed -> {1}".format(nm, str(ex).split("\n")[0]))
                return False
    log.append("TIME strain eqv read: {0:.2f} s".format(time.time() - t0)); t0 = time.time()
    ten_raws = []
    for nm in ("elastic_strain", "plastic_strain"):
        if nm == "plastic_strain" and _plastic_known_empty(ds):
            continue
        try:
            if not hasattr(dpf.operators.result, nm):
                if nm == "elastic_strain":
                    return False
                continue
            r = read_fields("wrapper", nm, ds, set_ids, None, scoping, raw=True)
            if _nonempty_raw(r):
                ten_raws.append(r)
            elif nm == "plastic_strain":
                _plastic_mark_empty(ds)
                log.append("SIGN: plastic_strain is empty (no plasticity)")
        except Exception as ex:
            if nm == "elastic_strain":
                log.append("SIGN (C#): elastic_strain failed -> {0}".format(str(ex).split("\n")[0]))
                return False
    log.append("TIME tensor read: {0:.2f} s".format(time.time() - t0)); t0 = time.time()
    if not eq_raws or not ten_raws:
        return False
    nsets = len(eq_raws[0])
    for r in eq_raws + ten_raws:
        if len(r) != nsets:
            log.append("SIGN (C#): field counts differ -> Python path")
            return False
    shear = 1.0
    for i in range(nsets):
        acc.SetBegin()
        for r in eq_raws:
            ids, data, comp = r[i]
            acc.SetAddEqv(ids, data, comp)
        for r in ten_raws:
            ids, data, comp = r[i]
            if int(acc.SetAddTensor(ids, data, comp)) < 0:
                return False
        if i == 0:
            shear = float(acc.DetectShear())
            log.append("SIGN: " + str(acc.ShearInfo))
        acc.SetEnd(shear, SIGN_TOL)
    log.append("SIGN (C#): {0} of {1} node values negative".format(int(acc.NegCount), int(acc.SignTotal)))
    log.append("TIME sign + max/min (C#): {0:.2f} s".format(time.time() - t0))
    return True


_PLASTIC_EMPTY = {}
_METHOD_CACHE = {}


def _rst_key(ds):
    return _CUR_RST[0]


def _plastic_known_empty(ds):
    return _PLASTIC_EMPTY.get(_rst_key(ds), False)


def _plastic_mark_empty(ds):
    _PLASTIC_EMPTY[_rst_key(ds)] = True


def read_extremes_native(nat, ds, dpf_model, mesh, node_ids, log, rst_path,
                         progress=None, method=None, set_ids=None):
    """C# accumulation of max/min strain and max temperature.
    Returns (acc, method); acc is None when the native path cannot be used."""
    node_set = list(node_ids)           # sorted id LIST (a Python set of 200k+ ids is very slow in IronPython)
    scoping = _node_scoping(node_set)
    steps = load_step_sets(dpf_model)
    if set_ids is None:
        set_ids = [sid for ls, sid, t in steps]
    set_ids = list(set_ids)
    if not set_ids:
        raise Exception("No load step selected.")
    log.append("Sets read: " + ", ".join(str(s) for s in set_ids))
    if method is None:
        method = _METHOD_CACHE.get(_rst_key(ds))
        if method is not None:
            log.append("STRAIN: method from cache {0}".format(method))
    if method is None:
        if progress:
            progress("Strain: detecting the result operator ...")
        t0 = time.time()
        method = _detect_method_fast(ds, set_ids[0], node_set, log)
        _METHOD_CACHE[_rst_key(ds)] = method
        log.append("TIME detect method: {0:.2f} s".format(time.time() - t0))
    if progress:
        progress("Strain: reading {0} set(s) ...".format(len(set_ids)))
    kind, what = method
    acc = nat.Acc(list(node_ids))
    if SIGNED_STRAIN:
        if not _signed_strain_native(acc, method, ds, set_ids, scoping, log):
            return None, method
    else:
        if kind == "sum":
            return None, method
        raw = read_fields(kind, what, ds, set_ids, None, scoping, raw=True)
        for ids, data, comp in raw:
            acc.AddStrain(ids, data, comp)
        log.append("Strain (C#): {0} field(s)".format(len(raw)))
    nstrain = int(acc.StrainCount())
    log.append("Strain (C#): {0} node".format(nstrain))
    if nstrain == 0:
        return None, method
    if progress:
        progress("Temperature: reading {0} set(s) ...".format(len(set_ids)))
    thermal = is_thermal_file(rst_path)
    got = 0
    t_tmp = time.time()
    for sc in ([scoping, None] if scoping is not None else [None]):
        try:
            for ids, data, comp in _fc_raw(_temp_fc(ds, set_ids, sc, thermal)):
                got += int(acc.AddTemp(ids, data, comp))
            if got > 0:
                break
        except Exception as e:
            log.append("TEMP (C#) failed -> {0}".format(str(e).split("\n")[0]))
    if got == 0:      # old per-set reader, results handed to the accumulator
        for nid, v in get_temp_max_map(ds, mesh, set_ids, set(node_set), None, log, thermal).items():
            acc.SetTemp(nid, v)
    log.append("Max temperature (C#): {0} node".format(int(acc.TempCount())))
    log.append("TIME temperature read: {0:.2f} s".format(time.time() - t_tmp))
    return acc, method


def compute_nodes_native(nat, acc, ns_ids, fits, cap):
    """Same result as compute_nodes(), computed in C#."""
    fits = sorted(fits, key=lambda f: f.temp)
    temps = [f.temp for f in fits]
    res = nat.Cyc.Compute(acc, sorted(ns_ids), temps, [f.A for f in fits], [f.b for f in fits],
                          [f.walker for f in fits], [f.r_ratio for f in fits], float(cap))
    nf = len(fits)
    ids = list(res.Ids); smax = list(res.Smax); smin = list(res.Smin)
    tmax = list(res.Tmax); cyc = list(res.Cyc); fin = list(res.Fin)
    rows = [(ids[i], smax[i], smin[i], tmax[i], cyc[i * nf:(i + 1) * nf], fin[i])
            for i in range(len(ids))]
    return rows, temps
# =====================================================================
# WINDOWS
# =====================================================================
def _make_list(x, y, w, h, cols):
    lv = ListView()
    lv.Location = Point(x, y); lv.Size = Size(w, h)
    lv.View = View.Details; lv.FullRowSelect = True; lv.GridLines = True
    lv.HideSelection = False; lv.Font = CTRL_FONT
    for text, cw in cols:
        lv.Columns.Add(text, cw)
    return lv


def _list_add(lv, values):
    it = ListViewItem(str(values[0]))
    for v in values[1:]:
        it.SubItems.Add(str(v))
    lv.Items.Add(it)
    return it


class LogForm(Form):
    def __init__(self, title, text):
        self.Text = title
        self.StartPosition = FormStartPosition.CenterScreen
        self.ClientSize = Size(760, 480); self.BackColor = Color.White
        tb = TextBox()
        tb.Multiline = True; tb.ReadOnly = True; tb.WordWrap = False
        tb.ScrollBars = ScrollBars.Both; tb.Font = Font("Consolas", 9)
        tb.Location = Point(10, 10); tb.Size = Size(740, 420)
        tb.Text = text.replace("\n", "\r\n")
        self.Controls.Add(tb)
        b = _grey_btn("Close", 90, 30); b.Location = Point(660, 438)
        b.DialogResult = DialogResult.Cancel
        self.Controls.Add(b); self.CancelButton = b


class ProgressDialog(Form):
    def __init__(self):
        self.Text = "Strain-Life - processing ..."; self.TopMost = True
        self.StartPosition = FormStartPosition.CenterScreen
        self.FormBorderStyle = FormBorderStyle.FixedSingle
        self.MaximizeBox = False; self.ControlBox = False
        self.ClientSize = Size(460, 72); self.BackColor = Color.White
        self.l1 = _lbl("Starting ...", 15, 14, 430)
        self.l2 = _lbl("", 15, 38, 430, bold=False)
        self.l2.ForeColor = Color.DimGray
        self.Controls.Add(self.l1); self.Controls.Add(self.l2)

    def update(self, a, b=""):
        self.l1.Text = a; self.l2.Text = b
        Application.DoEvents()


# ---------------------------------------------------------------------
# PROFILES (saved in the registry, like the Yield table profiles)
# ---------------------------------------------------------------------
_REG_KEY = r"Software\StrainLifeTool\Profiles"


def encode_profile(serie, entries):
    """entries {temp: {walker, r, rows}} -> one string."""
    parts = []
    for t in sorted(entries):
        en = entries[t]
        data = ";".join("{0!r}:{1!r}".format(x, y) for x, y in en["rows"])
        parts.append("{0!r}|{1!r}|{2!r}|{3}".format(t, en["walker"], en["r"], data))
    return serie.replace("#", " ").replace("|", " ") + "@" + "#".join(parts)


def decode_profile(raw):
    """-> (serie, entries)"""
    serie, _, body = raw.partition("@")
    entries = {}
    for item in body.split("#"):
        f = item.split("|")
        if len(f) != 4:
            continue
        rows = []
        for pr in f[3].split(";"):
            xy = pr.split(":")
            if len(xy) == 2:
                rows.append((float(xy[0]), float(xy[1])))
        entries[float(f[0])] = {"walker": float(f[1]), "r": float(f[2]), "rows": rows}
    return serie, entries


try:
    import Microsoft.Win32 as Win32

    def _reg_names():
        try:
            key = Win32.Registry.CurrentUser.OpenSubKey(_REG_KEY)
            if key is None:
                return []
            names = [str(n) for n in key.GetValueNames()]; key.Close()
            return sorted(names)
        except Exception:
            return []

    def _reg_save(name, raw):
        try:
            key = Win32.Registry.CurrentUser.CreateSubKey(_REG_KEY)
            key.SetValue(name, raw); key.Close()
            return True
        except Exception:
            return False

    def _reg_load(name):
        try:
            key = Win32.Registry.CurrentUser.OpenSubKey(_REG_KEY)
            if key is None:
                return None
            raw = key.GetValue(name); key.Close()
            return str(raw) if raw else None
        except Exception:
            return None

    def _reg_delete(name):
        try:
            key = Win32.Registry.CurrentUser.OpenSubKey(_REG_KEY, True)
            if key:
                key.DeleteValue(name, False); key.Close()
        except Exception:
            pass
except Exception:
    def _reg_names(): return []
    def _reg_save(n, r): return False
    def _reg_load(n): return None
    def _reg_delete(n): pass


def _input_dialog(title, prompt):
    dlg = Form()
    dlg.Text = title; dlg.StartPosition = FormStartPosition.CenterScreen
    dlg.FormBorderStyle = FormBorderStyle.FixedDialog
    dlg.MaximizeBox = False; dlg.MinimizeBox = False
    dlg.ClientSize = Size(360, 110); dlg.BackColor = Color.White
    dlg.Controls.Add(_lbl(prompt, 15, 12, 330, bold=False))
    tb = TextBox(); tb.Font = CTRL_FONT
    tb.Location = Point(15, 38); tb.Size = Size(330, 24)
    dlg.Controls.Add(tb)
    ok = _blue_btn("OK", 80, 28); ok.Location = Point(175, 72)
    ok.DialogResult = DialogResult.OK
    dlg.Controls.Add(ok); dlg.AcceptButton = ok
    ca = _grey_btn("Cancel", 80, 28); ca.Location = Point(265, 72)
    ca.DialogResult = DialogResult.Cancel
    dlg.Controls.Add(ca); dlg.CancelButton = ca
    if dlg.ShowDialog() == DialogResult.OK:
        return tb.Text.strip()
    return None


# ---------------------------------------------------------------------
# WINDOW 1 - Serie + per temperature: Walker, R ratio, Strain/Cycle grid
# ---------------------------------------------------------------------
NEW_MAT = "-- New --"


def ns_text(d):
    return d.ns_label or "no Name Selection"


class MaterialDialog(Form):
    """Edit one material (Serie + per-temperature Walker/R/strain-cycle data)."""
    def __init__(self, ns_label, key, serie, entries):
        self.action = "cancel"
        self.ns_label = ns_label
        self.key = key; self.serie = serie or "Serie 1"
        self.entries = dict((t, dict(en)) for t, en in entries.items())
        self.Text            = "Edit Material"
        self.StartPosition   = FormStartPosition.CenterParent
        self.FormBorderStyle = FormBorderStyle.FixedDialog
        self.MaximizeBox     = False; self.MinimizeBox = False
        self.ClientSize      = Size(700, 695)
        self.BackColor       = Color.White
        self._lbl_head = _lbl("", 15, 15, 400)
        self.Controls.Add(self._lbl_head)
        b_save = _blue_btn("Save", 60, 26); b_save.Location = Point(430, 14)
        b_save.Click += self._on_save
        self.Controls.Add(b_save)
        b_sas = _grey_btn("Save As", 70, 26); b_sas.Location = Point(496, 14)
        b_sas.Click += self._on_save_as
        self.Controls.Add(b_sas)
        b_dp = _red_btn("Delete", 65, 26); b_dp.Location = Point(572, 14)
        b_dp.Click += self._on_delete_material
        self.Controls.Add(b_dp)

        self.Controls.Add(_lbl("Serie:", 15, 58, 45, bold=False))
        self._tb_serie = TextBox(); self._tb_serie.Font = CTRL_FONT
        self._tb_serie.Location = Point(62, 55); self._tb_serie.Size = Size(90, 24)
        self.Controls.Add(self._tb_serie)
        self.Controls.Add(_lbl("Temperature:", 165, 58, 85, bold=False))
        self._tb_t = TextBox(); self._tb_t.Font = CTRL_FONT
        self._tb_t.Location = Point(252, 55); self._tb_t.Size = Size(65, 24)
        self.Controls.Add(self._tb_t)
        self.Controls.Add(_lbl("Walker Coefficient:", 330, 58, 120, bold=False))
        self._tb_w = TextBox(); self._tb_w.Font = CTRL_FONT
        self._tb_w.Location = Point(452, 55); self._tb_w.Size = Size(60, 24)
        self.Controls.Add(self._tb_w)
        self.Controls.Add(_lbl("R Ratio:", 525, 58, 60, bold=False))
        self._tb_r = TextBox(); self._tb_r.Font = CTRL_FONT
        self._tb_r.Location = Point(588, 55); self._tb_r.Size = Size(60, 24)
        self.Controls.Add(self._tb_r)

        self.Controls.Add(_lbl("Total Strain and Cycle:", 15, 92, 400))
        lbl2 = Label()
        lbl2.Text = "Paste here: copy the 2 columns (Total Strain | Cycle) in Excel, click the first cell and press Ctrl+V."
        lbl2.Location = Point(15, 112); lbl2.Size = Size(670, LBL_H)
        lbl2.Font = CTRL_FONT; lbl2.ForeColor = Color.FromArgb(0, 100, 200)
        self.Controls.Add(lbl2)

        self._grid = DataGridView()
        self._grid.Location              = Point(15, 135)
        self._grid.Size                  = Size(670, 230)
        self._grid.AllowUserToAddRows    = False
        self._grid.AllowUserToDeleteRows = False
        self._grid.RowHeadersVisible     = False
        self._grid.AutoSizeColumnsMode   = DataGridViewAutoSizeColumnsMode.Fill
        self._grid.Font                  = CTRL_FONT
        self._grid.BackgroundColor       = Color.White
        self._grid.GridColor             = Color.FromArgb(200, 200, 200)
        c1 = DataGridViewTextBoxColumn(); c1.Name = "strain"; c1.HeaderText = "Total Strain"
        c2 = DataGridViewTextBoxColumn(); c2.Name = "cycle";  c2.HeaderText = "Cycle"
        self._grid.Columns.Add(c1); self._grid.Columns.Add(c2)
        self._grid.KeyDown += self._on_grid_key
        self.Controls.Add(self._grid)
        self._set_grid([])
        self.Shown += self._on_shown

        b_ar = _grey_btn("+ Add Row", 100, 26); b_ar.Location = Point(15, 370)
        b_ar.Click += lambda s, e: self._grid.Rows.Add("", "")
        self.Controls.Add(b_ar)
        b_dr = _grey_btn("- Delete Row", 110, 26); b_dr.Location = Point(123, 370)
        b_dr.Click += self._del_row
        self.Controls.Add(b_dr)
        b_cl = _red_btn("Clear All", 90, 26); b_cl.Location = Point(241, 370)
        b_cl.Click += lambda s, e: self._set_grid([])
        self.Controls.Add(b_cl)
        b_pa = _blue_btn("Paste from Clipboard", 150, 26); b_pa.Location = Point(338, 370)
        b_pa.Click += lambda s, e: self._paste()
        self.Controls.Add(b_pa)
        b_add = _blue_btn("Add / Update", 190, 30); b_add.Location = Point(495, 368)
        b_add.Click += self._on_add
        self.Controls.Add(b_add)

        self.Controls.Add(_lbl("Added temperatures  (click a row to edit it)", 15, 412, 400))
        self._lv = _make_list(15, 435, 670, 150,
                              [("Temperature", 150), ("Walker Coefficient", 170), ("R Ratio", 150), ("Rows", 130)])
        self._lv.SelectedIndexChanged += self._on_select
        self.Controls.Add(self._lv)

        b_rem = _red_btn("Remove selected", 130, 30); b_rem.Location = Point(15, 592)
        b_rem.Click += self._on_remove
        self.Controls.Add(b_rem)
        b_next = _blue_btn("OK", 90, 32); b_next.Location = Point(495, 645)
        b_next.Click += self._on_ok
        self.Controls.Add(b_next)
        b_cancel = _grey_btn("Cancel", 90, 32); b_cancel.Location = Point(595, 645)
        b_cancel.DialogResult = DialogResult.Cancel
        self.Controls.Add(b_cancel); self.CancelButton = b_cancel

        self._tb_serie.Text = self.serie
        self._refresh_list()
        self._update_head()

    def _on_shown(self, s, e):
        try:
            self._grid.Focus()
            self._grid.CurrentCell = self._grid.Rows[0].Cells[0]
        except Exception:
            pass

    def _paste(self):
        import System.Windows.Forms as WF
        try:
            rows, skipped = parse_pairs(WF.Clipboard.GetText() or "")
        except Exception as ex:
            MessageBox.Show("Paste error: " + str(ex), "Strain-Life")
            return False
        if not rows:
            MessageBox.Show("The clipboard has no two-column numeric data.\n"
                            "Copy the Total Strain and Cycle columns in Excel first.",
                            "Strain-Life", MessageBoxButtons.OK, MessageBoxIcon.Information)
            return False
        self._set_grid(rows)
        return True

    def _on_grid_key(self, sender, ev):
        import System.Windows.Forms as WF
        if ev.Control and ev.KeyCode == WF.Keys.V:
            self._paste()
            ev.Handled = True

    def _del_row(self, s, e):
        if self._grid.SelectedRows.Count > 0:
            self._grid.Rows.RemoveAt(self._grid.SelectedRows[0].Index)
        elif self._grid.CurrentCell is not None:
            self._grid.Rows.RemoveAt(self._grid.CurrentCell.RowIndex)
        elif self._grid.Rows.Count > 0:
            self._grid.Rows.RemoveAt(self._grid.Rows.Count - 1)

    def _grid_rows(self):
        rows = []
        for i in range(self._grid.Rows.Count):
            try:
                a = self._grid.Rows[i].Cells[0].Value
                b = self._grid.Rows[i].Cells[1].Value
                if a is None or b is None:
                    continue
                rows.append((to_float(str(a)), to_float(str(b))))
            except Exception:
                pass
        return rows

    def _set_grid(self, rows):
        self._grid.Rows.Clear()
        for x, y in rows:
            self._grid.Rows.Add(trim_num(x), trim_num(y))
        for i in range(max(0, GRID_MIN_ROWS - len(rows))):     # empty white rows
            self._grid.Rows.Add("", "")

    # ---------------- list ----------------
    # ---------------- temperature list ----------------
    def _temps(self):
        return sorted(self.entries.keys())

    def _refresh_list(self):
        self._lv.Items.Clear()
        for t in self._temps():
            en = self.entries[t]
            _list_add(self._lv, [trim_num(t), trim_num(en["walker"]),
                                 trim_num(en["r"]), len(en["rows"])])

    def _on_select(self, s, e):
        idx = [int(i) for i in self._lv.SelectedIndices]
        if not idx:
            return
        t = self._temps()[idx[0]]
        en = self.entries[t]
        self._tb_t.Text = trim_num(t); self._tb_w.Text = trim_num(en["walker"])
        self._tb_r.Text = trim_num(en["r"]); self._set_grid(en["rows"])

    def _on_add(self, s, e):
        errs = []
        t = w = r = None
        try:
            t = to_float(self._tb_t.Text)
        except Exception:
            errs.append("- Temperature is not a valid number.")
        try:
            w = to_float(self._tb_w.Text)
        except Exception:
            errs.append("- Walker Coefficient is not a valid number.")
        try:
            r = to_float(self._tb_r.Text)
            if r >= 1.0:
                errs.append("- R Ratio must be less than 1.")
        except Exception:
            errs.append("- R Ratio is not a valid number.")
        rows = self._grid_rows()
        if len(rows) < 2:
            errs.append("- At least 2 valid (Total Strain, Cycle) rows are needed.")
        else:
            try:
                power_fit([x[0] for x in rows], [x[1] for x in rows])
            except Exception as ex:
                errs.append("- Power fit failed: " + str(ex).split("\n")[0])
        if errs:
            MessageBox.Show("\n".join(errs), "Check inputs",
                            MessageBoxButtons.OK, MessageBoxIcon.Warning)
            return
        self.entries[t] = {"walker": w, "r": r, "rows": rows}
        self._refresh_list()
        self._tb_t.Text = ""; self._tb_w.Text = ""; self._tb_r.Text = ""
        self._set_grid([])
        self._tb_t.Focus()

    def _on_remove(self, s, e):
        idx = [int(i) for i in self._lv.SelectedIndices]
        temps = self._temps()
        for i in idx:
            del self.entries[temps[i]]
        self._refresh_list()

    # ---------------- save / delete material ----------------
    def _commit(self):
        self.serie = self._tb_serie.Text.strip() or "Serie 1"

    def _update_head(self):
        self._lbl_head.Text = "Material:  {0}  ({1})".format(self.key or NEW_MAT, ns_text(self))

    def _save_name(self, name):
        self._commit()
        if not self.entries:
            MessageBox.Show("Add at least one temperature first (Add / Update).",
                            "Strain-Life", MessageBoxButtons.OK, MessageBoxIcon.Warning)
            return
        if _reg_save(name, encode_profile(self.serie, self.entries)):
            self.key = name
            self._update_head()
            MessageBox.Show("Material '{0}' saved.".format(name), "Saved",
                            MessageBoxButtons.OK, MessageBoxIcon.Information)
        else:
            MessageBox.Show("Material could not be saved.", "Strain-Life")

    def _on_save(self, s, e):
        if self.key is None:
            self._on_save_as(s, e)
        else:
            self._save_name(self.key)

    def _on_save_as(self, s, e):
        name = _input_dialog("Save As", "New material name:")
        if name:
            self._save_name(name)

    def _on_delete_material(self, s, e):
        name = self.key
        if name is None:
            MessageBox.Show("This material is not saved.", "Strain-Life")
            return
        if MessageBox.Show("Delete material '{0}'?".format(name), "Confirm",
                           MessageBoxButtons.YesNo, MessageBoxIcon.Question) == DialogResult.Yes:
            _reg_delete(name)
            self.key = None
            self._update_head()

    def _on_ok(self, s, e):
        self._commit()
        if not self.entries:
            MessageBox.Show("Add at least one temperature (Add / Update).", "Strain-Life",
                            MessageBoxButtons.OK, MessageBoxIcon.Warning)
            return
        self.action = "ok"
        self.DialogResult = DialogResult.OK; self.Close()



class _NsRow(object):
    pass


class SetupDialog(Form):
    ROW_H = 34
    TOP   = 62
    W     = 680

    def __init__(self, items):
        """items: [(ns_name, key, serie, entries)] from a previous visit (may be empty)."""
        self.action = "cancel"
        self.items = []
        self._rows = []
        self._loading = False
        self.Text            = "Strain-Life  -  Name Selections and materials"
        self.StartPosition   = FormStartPosition.CenterScreen
        self.FormBorderStyle = FormBorderStyle.Sizable
        self.MaximizeBox     = True; self.MinimizeBox = False
        self.AutoScroll      = True
        self.BackColor       = Color.White
        try:
            self._ns_names = collect_ns_names(None, None)
        except Exception:
            self._ns_names = []
        self.Controls.Add(_lbl("Strain-Life  (Walker equivalent strain, cycle per node)", 15, 12, 520))
        self.Controls.Add(_lbl("Name Selection(s):", 20, 38, 200))
        self.Controls.Add(_lbl("Material (Strain-Life):", 320, 38, 200))
        self._b_next = _blue_btn("Next  ->", 100, 32)
        self._b_next.Click += self._on_next
        self.Controls.Add(self._b_next)
        self._b_cancel = _grey_btn("Cancel", 90, 32)
        self._b_cancel.DialogResult = DialogResult.Cancel
        self.Controls.Add(self._b_cancel); self.CancelButton = self._b_cancel
        if items:
            for ns, key, serie, entries in items:
                self._new_row(ns, key, serie, entries)
        else:
            self._new_row(None, None, "Serie 1", {})
        self._relayout()

    def _new_row(self, ns, key, serie, entries):
        r = _NsRow()
        r.key = key; r.serie = serie
        r.entries = dict((t, dict(en)) for t, en in entries.items())
        r.cmb_ns = ComboBox(); r.cmb_ns.DropDownStyle = ComboBoxStyle.DropDownList
        r.cmb_ns.Font = CTRL_FONT; r.cmb_ns.Size = Size(230, 24)
        r.cmb_ns.Items.Add("-- Select --")
        for n in self._ns_names:
            r.cmb_ns.Items.Add(n)
        r.cmb_ns.SelectedIndex = (self._ns_names.index(ns) + 1) if ns in self._ns_names else 0
        attach_ns_name_warning(r.cmb_ns)
        r.ba = Button(); r.ba.Text = "+"; r.ba.Size = Size(26, 24)
        r.ba.BackColor = BTN_BLUE; r.ba.ForeColor = Color.White; r.ba.FlatStyle = 0
        r.ba.Click += self._on_add_row
        r.br = Button(); r.br.Text = "-"; r.br.Size = Size(26, 24)
        r.br.BackColor = BTN_RED; r.br.ForeColor = Color.White; r.br.FlatStyle = 0
        r.br.Click += lambda s, e, row=r: self._on_remove_row(row)
        r.cmb_mat = ComboBox(); r.cmb_mat.DropDownStyle = ComboBoxStyle.DropDownList
        r.cmb_mat.Font = CTRL_FONT; r.cmb_mat.Size = Size(150, 24)
        self._fill_mat_combo(r)
        r.cmb_mat.SelectedIndexChanged += lambda s, e, row=r: self._on_mat_changed(row)
        r.be = _blue_btn("Add/Edit", 85, 26)
        r.be.Click += lambda s, e, row=r: self._on_edit(row)
        r.lbl = Label(); r.lbl.Font = CTRL_FONT; r.lbl.Size = Size(90, LBL_H)
        r.lbl.ForeColor = Color.DimGray
        for c in (r.cmb_ns, r.ba, r.br, r.cmb_mat, r.be, r.lbl):
            self.Controls.Add(c)
        self._rows.append(r)
        self._set_info(r)
        return r

    def _set_info(self, r):
        n = len(r.entries)
        r.lbl.Text = "{0} temp.".format(n) if n else "(empty)"

    def _on_add_row(self, s, e):
        a = self._rows[-1]      # the new row starts with a copy of the last material
        self._new_row(None, a.key, a.serie, a.entries)
        self._relayout()

    def _on_remove_row(self, row):
        if len(self._rows) <= 1:
            return
        for c in (row.cmb_ns, row.ba, row.br, row.cmb_mat, row.be, row.lbl):
            self.Controls.Remove(c)
        self._rows.remove(row)
        self._relayout()

    def _fill_mat_combo(self, row):
        self._loading = True
        row.cmb_mat.Items.Clear()
        row.cmb_mat.Items.Add(NEW_MAT)
        names = _reg_names()
        for n in names:
            row.cmb_mat.Items.Add(n)
        row.cmb_mat.SelectedIndex = (names.index(row.key) + 1) if row.key in names else 0
        self._loading = False

    def _refresh_all_materials(self):
        names = _reg_names()
        for r in self._rows:
            if r.key is not None and r.key not in names:
                r.key = None
            self._fill_mat_combo(r)

    def _on_mat_changed(self, row):
        if self._loading:
            return
        if row.cmb_mat.SelectedIndex <= 0:
            row.key = None
            return
        name = safe_str(row.cmb_mat.SelectedItem)
        raw = _reg_load(name)
        if raw:
            try:
                serie, entries = decode_profile(raw)
                row.key = name; row.serie = serie or "Serie 1"; row.entries = entries
                self._set_info(row)
            except Exception:
                MessageBox.Show("Material could not be read.", "Strain-Life")

    def _on_edit(self, row):
        ns = safe_str(row.cmb_ns.SelectedItem) if row.cmb_ns.SelectedIndex > 0 else None
        d = MaterialDialog(ns, row.key, row.serie, row.entries)
        d.ShowDialog(self)
        if d.action == "ok":
            row.key = d.key; row.serie = d.serie; row.entries = d.entries
        elif d.key is not None and d.key == row.key:
            pass
        self._refresh_all_materials()
        self._set_info(row)

    def _relayout(self):
        y = self.TOP
        for r in self._rows:
            r.cmb_ns.Location = Point(20, y); r.ba.Location = Point(256, y); r.br.Location = Point(288, y)
            r.cmb_mat.Location = Point(320, y); r.be.Location = Point(476, y - 1)
            r.lbl.Location = Point(568, y + 4)
            y += self.ROW_H
        self._b_next.Location = Point(self.W - 220, y + 14)
        self._b_cancel.Location = Point(self.W - 112, y + 14)
        need = y + 66
        try:
            avail = int(Screen.PrimaryScreen.WorkingArea.Height) - 90
        except Exception:
            avail = need
        self.AutoScrollMinSize = Size(self.W, need)
        self.ClientSize = Size(self.W, min(need, avail))

    def _on_next(self, s, e):
        items = []
        errs = []
        for i, r in enumerate(self._rows):
            if r.cmb_ns.SelectedIndex <= 0:
                continue
            ns = safe_str(r.cmb_ns.SelectedItem)
            if not r.entries:
                errs.append("- Row {0} ({1}): no material data. Click Add/Edit.".format(i + 1, ns))
                continue
            items.append((ns, r.key, r.serie, dict((t, dict(en)) for t, en in r.entries.items())))
        if not items and not errs:
            errs.append("- Select at least one Name Selection.")
        if errs:
            MessageBox.Show("\n".join(errs), "Check inputs",
                            MessageBoxButtons.OK, MessageBoxIcon.Warning)
            return
        self.items = items
        self.action = "next"
        self.DialogResult = DialogResult.OK; self.Close()


# ---------------------------------------------------------------------
# WINDOW 3 - analysis / RST / Named Selection / cap
# ---------------------------------------------------------------------
class RunDialog(Form):
    def __init__(self, analyses, prev_cap):
        self.action = "cancel"
        self._analyses = analyses
        self.ds = None; self.dpf_model = None; self.rst_path = ""
        self.analysis = None; self.ns_items = []; self.cap = prev_cap
        self.Text            = "Strain-Life  -  Analysis / RST"
        self.StartPosition   = FormStartPosition.CenterScreen
        self.FormBorderStyle = FormBorderStyle.FixedDialog
        self.MaximizeBox     = False; self.MinimizeBox = False
        self.ClientSize      = Size(580, 372); self.BackColor = Color.White

        self.Controls.Add(_lbl("Analysis:", 15, 18, 140))
        self._cmb_an = ComboBox(); self._cmb_an.DropDownStyle = ComboBoxStyle.DropDownList
        self._cmb_an.Font = CTRL_FONT
        self._cmb_an.Location = Point(165, 15); self._cmb_an.Size = Size(400, 24)
        sel = 0
        for i, a in enumerate(analyses):
            nm = safe_str(getattr(a, "Name", "Analysis {0}".format(i + 1)))
            self._cmb_an.Items.Add(nm)
            try:
                if "static" in safe_str(a.AnalysisType).lower() and sel == 0:
                    sel = i
            except Exception:
                pass
        if analyses:
            self._cmb_an.SelectedIndex = sel
        self._cmb_an.SelectedIndexChanged += self._on_analysis
        self.Controls.Add(self._cmb_an)

        self.Controls.Add(_lbl("RST file:", 15, 58, 140))
        self._tb_rst = TextBox(); self._tb_rst.Font = CTRL_FONT; self._tb_rst.ReadOnly = True
        self._tb_rst.Location = Point(165, 55); self._tb_rst.Size = Size(300, 24)
        self.Controls.Add(self._tb_rst)
        b_br = _grey_btn("Browse ...", 85, 26); b_br.Location = Point(472, 54)
        b_br.Click += self._on_browse
        self.Controls.Add(b_br)

        self.Controls.Add(_lbl("Cycle upper limit:", 15, 98, 140))
        self._tb_cap = TextBox(); self._tb_cap.Font = CTRL_FONT
        self._tb_cap.Location = Point(165, 95); self._tb_cap.Size = Size(100, 24)
        self._tb_cap.Text = "{0:g}".format(prev_cap)
        self.Controls.Add(self._tb_cap)
        note = Label()
        note.Text = ("Infinite life, or any result above this limit, is set to the limit value. "
                     "The contour shows the cycle value itself (not log).")
        note.Location = Point(275, 90); note.Size = Size(290, 52)
        note.Font = CTRL_FONT; note.ForeColor = Color.DimGray
        self.Controls.Add(note)

        self.Controls.Add(_lbl("Steps to include:", 15, 138, 140))
        b_all = _grey_btn("All", 50, 24); b_all.Location = Point(165, 134)
        b_all.Click += lambda s, e: self._check_all(True)
        self.Controls.Add(b_all)
        b_none = _grey_btn("Clear", 55, 24); b_none.Location = Point(222, 134)
        b_none.Click += lambda s, e: self._check_all(False)
        self.Controls.Add(b_none)
        self._lbl_steps = Label()
        self._lbl_steps.Font = CTRL_FONT; self._lbl_steps.ForeColor = Color.DimGray
        self._lbl_steps.Location = Point(290, 138); self._lbl_steps.Size = Size(275, LBL_H)
        self.Controls.Add(self._lbl_steps)
        self._clb = CheckedListBox()
        self._clb.Location = Point(15, 166); self._clb.Size = Size(550, 100)
        self._clb.CheckOnClick = True; self._clb.MultiColumn = True
        self._clb.ColumnWidth = 170; self._clb.Font = CTRL_FONT
        self.Controls.Add(self._clb)
        self._steps = []

        info = Label()
        info.Text = ("Only the last result set of each selected load step is read (no substeps, "
                     "time 0 excluded). The max / min Equivalent Total Strain and the max "
                     "temperature of each node over these steps are used.")
        info.Location = Point(15, 274); info.Size = Size(550, 44)
        info.Font = CTRL_FONT; info.ForeColor = Color.FromArgb(0, 100, 200)
        self.Controls.Add(info)

        b_back = _grey_btn("<- Back", 85, 32); b_back.Location = Point(15, 326)
        b_back.Click += self._on_back
        self.Controls.Add(b_back)
        b_run = _blue_btn("Run", 90, 32); b_run.Location = Point(380, 326)
        b_run.Click += self._on_run
        self.Controls.Add(b_run)
        b_cancel = _grey_btn("Cancel", 85, 32); b_cancel.Location = Point(480, 326)
        b_cancel.DialogResult = DialogResult.Cancel
        self.Controls.Add(b_cancel); self.CancelButton = b_cancel

        if analyses:
            self._on_analysis(None, None)

    def _on_analysis(self, s, e):
        if self._cmb_an.SelectedIndex < 0:
            return
        a = self._analyses[self._cmb_an.SelectedIndex]
        try:
            rst = safe_str(a.ResultFileName)
        except Exception:
            rst = ""
        self._load_rst(rst if rst and os.path.exists(rst) else "")

    def _on_browse(self, s, e):
        dlg = OpenFileDialog()
        dlg.Filter = "Ansys Result File (*.rst;*.rth)|*.rst;*.rth|All files (*.*)|*.*"
        if self.rst_path and os.path.exists(self.rst_path):
            dlg.InitialDirectory = os.path.dirname(self.rst_path)
        if dlg.ShowDialog() == DialogResult.OK:
            self._load_rst(dlg.FileName)

    def _load_rst(self, path):
        self.ds = None; self.dpf_model = None; self.rst_path = path
        self._tb_rst.Text = path if path else "(no result file - solve or browse)"
        if path:
            try:
                self.ds, self.dpf_model = dpf_load(path)
            except Exception as ex:
                MessageBox.Show("RST could not be read:\n" + safe_str(ex), "Error")
                self.ds = None; self.dpf_model = None
        self._fill_steps()

    def _fill_steps(self):
        self._clb.Items.Clear()
        self._steps = []
        self._lbl_steps.Text = ""
        if self.dpf_model is None:
            return
        try:
            an = None
            try:
                if self._cmb_an.SelectedIndex >= 0:
                    an = self._analyses[self._cmb_an.SelectedIndex]
            except Exception:
                an = None
            STEP_ANALYSIS[0] = an
            self._steps = load_step_sets(self.dpf_model, an)
            total = get_num_sets(self.dpf_model)
        except Exception as ex:
            MessageBox.Show("Load steps could not be read:\n" + safe_str(ex), "Strain-Life")
            return
        for ls, sid, t in self._steps:
            self._clb.Items.Add("Step {0}  (t={1:g})".format(ls, t), True)
        self._lbl_steps.Text = "{0} load step(s), {1} result set(s) in the file".format(
            len(self._steps), total)

    def _check_all(self, state):
        for i in range(self._clb.Items.Count):
            self._clb.SetItemChecked(i, state)

    def _on_back(self, s, e):
        try:
            self.cap = to_float(self._tb_cap.Text)
        except Exception:
            pass
        self.action = "back"
        self.DialogResult = DialogResult.OK; self.Close()

    def _on_run(self, s, e):
        errs = []
        if self.ds is None:
            errs.append("- No valid RST file.")
        try:
            cap = to_float(self._tb_cap.Text)
            if cap <= 0:
                errs.append("- Cycle upper limit must be > 0.")
        except Exception:
            errs.append("- Cycle upper limit is not a number.")
            cap = DEFAULT_CAP
        sel = [self._steps[i][1] for i in range(self._clb.Items.Count)
               if self._clb.GetItemChecked(i)]
        if self.ds is not None and not sel:
            errs.append("- Select at least one step.")
        if errs:
            MessageBox.Show("\n".join(errs), "Missing input",
                            MessageBoxButtons.OK, MessageBoxIcon.Warning)
            return
        self.analysis = self._analyses[self._cmb_an.SelectedIndex]
        self.set_ids = sel
        self.cap = cap
        self.action = "run"
        self.DialogResult = DialogResult.OK; self.Close()


# ---------------------------------------------------------------------
# RESULTS WINDOW
# ---------------------------------------------------------------------
class ResultsForm(Form):
    def __init__(self, entries, cap, info, export_fn, info2="", log_text=""):
        self._export_fn = export_fn
        self._log_text = log_text
        self._entries = entries
        self.Text            = "Strain-Life  -  Results"
        self.StartPosition   = FormStartPosition.CenterScreen
        self.ClientSize      = Size(900, 640); self.BackColor = Color.White
        self.MinimizeBox = False

        l_info = _lbl(info, 15, 10, 870, bold=True)
        l_info.Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right
        self.Controls.Add(l_info)
        l_t = Label(); l_t.Text = info2; l_t.Font = CTRL_FONT; l_t.ForeColor = Color.DimGray
        l_t.Location = Point(15, 28); l_t.Size = Size(870, 14)
        l_t.Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right
        self.Controls.Add(l_t)

        self.Controls.Add(_lbl("Result:", 15, 48, 55))
        self._cmb = ComboBox(); self._cmb.DropDownStyle = ComboBoxStyle.DropDownList
        self._cmb.Font = CTRL_FONT
        self._cmb.Location = Point(75, 45); self._cmb.Size = Size(500, 24)
        for en in entries:
            self._cmb.Items.Add(en.title)
        self._cmb.SelectedIndexChanged += self._fill
        self.Controls.Add(self._cmb)

        nfit = max(len(en.fits) for en in entries) + 1
        self._lv1 = _make_list(15, 75, 870, 28 + 20 * min(nfit, 6),
                               [("Serie", 85), ("Temperature", 85), ("Walker Coefficient", 115),
                                ("R Ratio", 65), ("Trendline Coefficient", 150),
                                ("Trendline Exponent", 135), ("Critical node", 100),
                                ("Min cycle", 130)])
        self._lv1.Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right
        self.Controls.Add(self._lv1)

        y2 = 75 + self._lv1.Height + 10
        self._l_title = _lbl("", 15, y2, 870, bold=False)
        self._l_title.Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right
        self.Controls.Add(self._l_title)
        self._lv2 = _make_list(15, y2 + 24, 870, 640 - (y2 + 24) - 55, [("Node", 80)])
        self._lv2.Anchor = (AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right |
                            AnchorStyles.Bottom)
        self.Controls.Add(self._lv2)

        b_x = _blue_btn("Export to Excel", 140, 32); b_x.Location = Point(15, 640 - 45)
        b_x.Anchor = AnchorStyles.Bottom | AnchorStyles.Left
        b_x.Click += self._on_export
        self.Controls.Add(b_x)
        b_l = Button(); b_l.Text = "Log"; b_l.Font = CTRL_FONT; b_l.Size = Size(80, 32)
        b_l.Location = Point(165, 640 - 45); b_l.Anchor = AnchorStyles.Bottom | AnchorStyles.Left
        b_l.Click += lambda s_, e_: LogForm("Strain-Life - log (copy this)", self._log_text).ShowDialog()
        self.Controls.Add(b_l)
        b_c = _grey_btn("Close", 90, 32); b_c.Location = Point(795, 640 - 45)
        b_c.Anchor = AnchorStyles.Bottom | AnchorStyles.Right
        b_c.DialogResult = DialogResult.Cancel
        self.Controls.Add(b_c); self.CancelButton = b_c
        self.MinimumSize = Size(600, 400)
        self._cmb.SelectedIndex = 0

    def _fill(self, s, e):
        i = self._cmb.SelectedIndex
        if i < 0:
            return
        en = self._entries[i]
        self._lv1.Items.Clear()
        for k, f in enumerate(en.fits):
            try:
                best = min(en.rows, key=lambda r: (r[4][k], r[0]))
                crit = [best[0], fmt_cycle(best[4][k])]
            except Exception:
                crit = ["", ""]
            _list_add(self._lv1, [en.serie, trim_num(f.temp), trim_num(f.walker),
                                  trim_num(f.r_ratio), trim_num(f.A), trim_num(f.b)] + crit)
        try:
            bf = min(en.rows, key=lambda r: (r[5], r[0]))
            _list_add(self._lv1, ["FINAL", "at max temp", "", "", "", "", bf[0], fmt_cycle(bf[5])])
        except Exception:
            pass
        rows = en.rows
        shown = rows[:MAX_TABLE_ROWS]
        t = "Node results: {0} nodes, lowest cycle first".format(len(rows))
        if len(rows) > len(shown):
            t += "  (first {0} shown - Export has all)".format(len(shown))
        self._l_title.Text = t
        self._lv2.BeginUpdate()
        self._lv2.Items.Clear(); self._lv2.Columns.Clear()
        for text, cw in ([("Node", 80), ("Max strain", 100), ("Min strain", 100), ("Max temp", 80)] +
                         [("Cycle @ " + trim_num(tt), 105) for tt in en.temps]):
            self._lv2.Columns.Add(text, cw)
        for r in shown:
            vals = [r[0], "{0:.6g}".format(r[1]), "{0:.6g}".format(r[2]),
                    "{0:.4g}".format(r[3])]
            vals += [fmt_cycle(c) for c in r[4]]
            _list_add(self._lv2, vals)
        self._lv2.EndUpdate()

    def _on_export(self, s, e):
        self._export_fn()
# =====================================================================
# EXPORT TO EXCEL  (optional)
# =====================================================================
def _sheet_title(text, used):
    s = "".join(c if c not in '[]:*?/\\' else "_" for c in text)[:28] or "Nodes"
    base = s; n = 2
    while s in used:
        s = "{0}_{1}".format(base[:26], n); n += 1
    used.add(s)
    return s


def _write_node_sheets(app, wb, sheets, progress=None):
    import System
    used = set(["Strain Life"])
    for title, header, table in sheets:
        if progress:
            progress("Writing node results: " + title)
        ws2 = wb.Sheets.Add(System.Reflection.Missing.Value, wb.Sheets[wb.Sheets.Count])
        try:
            ws2.Name = _sheet_title(title, used)
        except Exception:
            pass
        nr = len(table) + 1; nc = len(header)
        arr = System.Array.CreateInstance(System.Object, nr, nc)
        for j, h in enumerate(header):
            arr[0, j] = h
        for i, row in enumerate(table):
            for j, v in enumerate(row):
                arr[i + 1, j] = v
        rng = ws2.Range(ws2.Cells[1, 1], ws2.Cells[nr, nc])
        rng.Value2 = arr
        try:
            ws2.Range(ws2.Cells[1, 1], ws2.Cells[1, nc]).Font.Bold = True
            ws2.Columns.AutoFit()
        except Exception:
            pass


class Entry(object):
    """One result: a Name Selection with one material."""
    def __init__(self, ns, mat_label, serie, fits, temps, rows):
        self.ns = ns; self.mat_label = mat_label; self.serie = serie
        self.fits = fits; self.temps = temps; self.rows = rows
        self.title = "{0}  |  {1}".format(ns, mat_label)


def make_export(entries, cap):
    """Returns a function that builds the Excel: temperature blocks per material
    + one node sheet per result."""
    def export():
        datasets = []
        done = set()
        for en in entries:
            if en.mat_label in done:
                continue
            done.add(en.mat_label)
            same = [e2 for e2 in entries if e2.mat_label == en.mat_label]
            allrows = [r for e2 in same for r in e2.rows]
            for k, f in enumerate(en.fits):
                # critical node = lowest cycle at this temperature (all results of this material)
                best = min(allrows, key=lambda r: (r[4][k], r[0]))
                b5, b6 = best[1], best[2]
                if b5 <= 0.0:                      # compression only: larger magnitude first (like node_cycle)
                    b5, b6 = b6, b5
                ds = DataSet(f.temp, en.serie, f.r_ratio, f.walker, b5, b6, f.rows)
                ds.note = "Critical node (lowest cycle at this T): {0}".format(best[0])
                datasets.append(ds)
        sheets = []
        for en in entries:
            header = ["Node ID", "Max Strain", "Min Strain", "Max Temp"]
            header += ["Cycle @ " + trim_num(t) for t in en.temps] + ["Final Cycle"]
            table = [[r[0], r[1], r[2], r[3]] + list(r[4]) + [r[5]] for r in en.rows]
            sheets.append(("Nodes " + en.title.replace("  |  ", " "), header, table))
        wf = WaitForm()
        try:
            wf.Show()
            Cursor.Current = Cursors.WaitCursor
            res = build_excel(datasets, wf.update, node_table=sheets)
        except Exception as ex:
            try:
                wf.Close()
            except Exception:
                pass
            Cursor.Current = Cursors.Default
            MessageBox.Show("Excel error  (step: {0}):\n{1}".format(
                _STEP[0], str(ex).split("\n")[0]), "Error",
                MessageBoxButtons.OK, MessageBoxIcon.Error)
            return
        try:
            wf.Close()
        except Exception:
            pass
        Cursor.Current = Cursors.Default
    return export


# =====================================================================
# MECHANICAL PYTHON RESULT
# =====================================================================
def reverse_legend():
    """Red = minimum life, blue = maximum life (Mechanical default is the opposite).
    1) reverse the band colours one by one, 2) fallback: Reverse Rainbow scheme.
    Returns '' on success or a short message."""
    try:
        leg = Ansys.Mechanical.Graphics.Tools.CurrentLegendSettings()
    except Exception as ex:
        return "Legend not available ({0}); set Legend > Color Scheme > Reverse Rainbow.".format(
            str(ex).split("\n")[0])
    try:
        n = int(leg.NumberOfBands)
        cols = [leg.GetBandColor(i) for i in range(n)]
        for i in range(n):
            leg.SetBandColor(i, cols[n - 1 - i])
        return ""
    except Exception as ex1:
        try:
            import System
            et = leg.ColorScheme.GetType()
            leg.ColorScheme = System.Enum.Parse(et, "ReverseRainbow")
            return ""
        except Exception as ex2:
            return "Legend could not be reversed ({0}); set Legend > Color Scheme > Reverse Rainbow.".format(
                str(ex2).split("\n")[0])


EXTRA_REDRAW = False      # True = old behaviour (re-activate solution + result, ~4-7 s more)


def add_contour(analysis, rows, ns_name, summary, mat_label="", log=None):
    def _lg(label, t0):
        if log is not None:
            log.append("TIME contour {0}: {1:.2f} s".format(label, time.time() - t0))
        return time.time()

    t0 = time.time()
    sol = analysis.Solution
    base = "StrainLife_Cycle_{0}".format(ascii_tag(ns_name))
    if mat_label:
        base += "_" + ascii_tag(mat_label, 20)
    used = set()
    for ch in list(sol.Children):
        try:
            used.add(str(ch.Name))
        except Exception:
            pass
    rname = base; n = 2
    while rname in used:                 # never overwrite: _2, _3, ...
        rname = "{0}_{1}".format(base, n); n += 1
    pr = sol.AddPythonResult()
    pr.Name = rname
    t0 = _lg("add object", t0)
    code = build_dpf_code(dict((r[0], r[5]) for r in rows), rname)
    t0 = _lg("pack values ({0} KB script)".format(len(code) // 1024), t0)
    pr.Text = code
    t0 = _lg("set script", t0)
    try:
        pr.Connect()
    except Exception:
        pass
    t0 = _lg("connect", t0)
    # evaluate ONLY the new result (sol.EvaluateAllResults would recompute every other result in the tree)
    done = False
    try:
        pr.EvaluateAllResults()
        done = True
    except Exception as ex:
        if log is not None:
            log.append("pr.EvaluateAllResults failed -> {0}".format(safe_str(ex).split("\n")[0]))
    if not done:
        try:
            sol.EvaluateAllResults()
        except Exception:
            pass
    t0 = _lg("evaluate", t0)
    try:
        c = pr.AddComment(); c.Text = summary
    except Exception:
        pass
    try:
        pr.Activate()
    except Exception:
        pass
    t0 = _lg("activate", t0)
    msg = reverse_legend()
    t0 = _lg("legend", t0)
    if EXTRA_REDRAW:
        # (slow) re-activate the solution + result so that the node points pick up the new colours too
        try:
            ExtAPI.DataModel.Tree.Activate([sol])
        except Exception:
            pass
        try:
            pr.Activate()
        except Exception:
            pass
    try:
        ExtAPI.Graphics.Redraw()
    except Exception:
        pass
    _lg("redraw", t0)
    return pr, msg


# =====================================================================
# WIZARD + MAIN
# =====================================================================
def run_wizard(analyses):
    """Returns (items, run_dialog) or None.  items = [(ns, key, serie, entries)]."""
    items = []
    cap = DEFAULT_CAP
    step = 0
    while True:
        if step == 0:
            d = SetupDialog(items)
            d.ShowDialog()
            if d.action != "next":
                return None
            items = d.items
            step = 1
        else:
            d = RunDialog(analyses, cap)
            d.ShowDialog()
            if d.action == "back":
                step = 0; cap = d.cap
                continue
            if d.action != "run":
                return None
            d.ns_items = items
            return items, d


def material_fits(key, serie, entries):
    """-> (label, fits).  Unsaved material: label 'New (<serie>)'."""
    label = key if key else "New ({0})".format(serie)
    fits = [TempFit(t, entries[t]["walker"], entries[t]["r"], entries[t]["rows"])
            for t in sorted(entries)]
    return label, fits


def _gc2():
    try:
        import System
        return int(System.GC.CollectionCount(2))
    except Exception:
        return 0


def run_calculation(d, prog, log):
    """Returns list of Entry.  d.timing gets a one-line timing summary."""
    ds, model = d.ds, d.dpf_model
    T = []
    t0 = [time.time()]

    def lap(label):
        now = time.time()
        T.append("{0} {1:.1f}".format(label, now - t0[0]))
        log.append("TIME {0}: {1:.2f} s".format(label, now - t0[0]))
        t0[0] = now

    prog.update("Preparing ...")
    nat = native()
    if nat is None:
        log.append("C# accelerator not available -> Python path ({0})".format(_NAT["err"]))
    lap("compile" if nat is not None else "python")
    prog.update("Reading mesh ...")
    mesh = get_mesh(ds, model, log)
    _RUN_MESH[0] = mesh
    lap("mesh")
    coords = None
    if nat is not None:
        try:
            coords, unit = build_coords_fast(nat, mesh, log)
        except Exception as ex:
            log.append("C# coordinates failed -> {0}".format(safe_str(ex).split("\n")[0]))
            coords = None
    if coords is None:
        coords, unit = build_coords_dict(ds, model, mesh, log)
    lap("coords")
    ns_ids = {}
    union_list = []
    for ns, key, serie, ents in d.ns_items:
        if ns in ns_ids:
            continue
        prog.update("Resolving Name Selection ...", ns)
        t_ns = time.time()
        ids = resolve_ns_ids(ds, ns, False, log, coords)
        log.append("TIME NS '{0}' resolve: {1:.2f} s".format(ns, time.time() - t_ns))
        if not ids:
            raise Exception("Name Selection '{0}' could not be converted to RST nodes.".format(ns))
        log.append("NS '{0}': {1} nodes".format(ns, len(ids)))
        t_ns2 = time.time()
        ids = sorted(ids)
        ns_ids[ns] = ids
        union_list = ids if not union_list else sorted(set(union_list) | set(ids))
        log.append("TIME NS id lists: {0:.2f} s".format(time.time() - t_ns2))
    lap("NS")
    progress = lambda t: prog.update(t, ", ".join(sorted(ns_ids)))
    set_ids = getattr(d, "set_ids", None)
    acc = None
    method = None
    if nat is not None:
        try:
            acc, method = read_extremes_native(nat, ds, model, mesh, union_list, log, d.rst_path,
                                               progress=progress, set_ids=set_ids)
        except Exception as ex:
            log.append("C# read failed -> {0}".format(safe_str(ex).split("\n")[0]))
            acc = None
    node_strain = tmax = None
    if acc is None:
        node_strain, tmax, method = read_node_extremes(
            ds, model, mesh, union_list, log, d.rst_path,
            progress=progress, method=method, set_ids=set_ids)
        if not node_strain:
            raise Exception("No strain values were read for the Name Selection nodes.")
    lap("read RST")
    entries = []
    for ns, key, serie, ents in d.ns_items:
        label, fits = material_fits(key, serie, ents)
        prog.update("Computing cycles ...", "{0}  |  {1}".format(ns, label))
        if acc is not None:
            if len(fits) > 1 and int(acc.TempCount()) == 0:
                raise Exception("No node temperatures could be read from the RST "
                                "(needed for interpolation).")
            rows, temps = compute_nodes_native(nat, acc, ns_ids[ns], fits, d.cap)
        else:
            if len(fits) > 1 and not tmax:
                raise Exception("No node temperatures could be read from the RST "
                                "(needed for interpolation).")
            _nsset = set(ns_ids[ns])
            sub = dict((n, v) for n, v in node_strain.items() if n in _nsset)
            rows, temps = compute_nodes(fits, sub, tmax, d.cap)
        if not rows:
            raise Exception("No node of '{0}' has strain and temperature.".format(ns))
        entries.append(Entry(ns, label, serie, sorted(fits, key=lambda f: f.temp), temps, rows))
    lap("cycles")
    log.append("Strain method: {0}".format(method))
    d.timing = "{0}  |  {1} s".format("C#" if acc is not None else "Python", "  ".join(T))
    return entries


def main():
    try:
        model = ExtAPI.DataModel.Project.Model
        analyses = list(model.Analyses)
    except Exception:
        analyses = []
    if not analyses:
        MessageBox.Show("No analysis found in the project.", "Strain-Life",
                        MessageBoxButtons.OK, MessageBoxIcon.Error)
        return
    native_start()                 # compile the C# part while the wizard windows are open
    w = run_wizard(analyses)
    if w is None:
        return
    ns_items, d = w
    log = []
    t_all = time.time()
    prog = ProgressDialog()
    prog.Show()
    try:
        Cursor.Current = Cursors.WaitCursor
        entries = run_calculation(d, prog, log)
        tc_sum = [0.0]
        for en in entries:
            rows = en.rows
            nmin = rows[0]
            cap_n = len([r for r in rows if r[5] >= d.cap])
            summary = ("Strain-Life cycle | NS={0} | Material={1} | nodes={2} | min cycle={3} @ node {4} "
                       "| nodes at the upper limit ({5:g}): {6} of {2}").format(
                           en.ns, en.mat_label, len(rows), fmt_cycle(nmin[5]), nmin[0], d.cap, cap_n)
            prog.update("Creating Python Result ...", en.title)
            t_c = time.time()
            _pr, legend_msg = add_contour(d.analysis, rows, en.ns, summary, en.mat_label, log)
            tc_sum[0] += time.time() - t_c
            if legend_msg:
                log.append(legend_msg)
        info = "{0} result(s) created.  Min cycle overall: {1}".format(
            len(entries), fmt_cycle(min(en.rows[0][5] for en in entries)))
    except Exception as ex:
        try:
            prog.Close()
        except Exception:
            pass
        Cursor.Current = Cursors.Default
        log.append("HATA: " + safe_str(ex))
        LogForm("Strain-Life - error (copy this log)", "\n".join(log)).ShowDialog()
        return
    try:
        prog.Close()
    except Exception:
        pass
    Cursor.Current = Cursors.Default
    info2 = "Time: {0}  |  contour {1:.1f} s  |  total {2:.1f} s".format(
        getattr(d, "timing", ""), tc_sum[0], time.time() - t_all)
    ResultsForm(entries, d.cap, info, make_export(entries, d.cap), info2, "\n".join(log)).ShowDialog()


if not os.environ.get("STRAIN_LIFE_NO_RUN"):
    main()
