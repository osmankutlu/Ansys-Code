# cs_probe.py  -  run in Mechanical (Automation > Scripting, or the console button) with the
# Imported Load (e.g. Imported Displacement) SELECTED in the tree. It only writes a report
# (shown in a window + copied to the clipboard + saved to %TEMP%\cs_probe_report.txt).
# At the end it tries to set the Coordinate System / 2D Projection and puts the original values back.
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


def has_table(o):
    try:
        o.GetTableByName("Tabular Data")
        return True
    except:
        return False


def scan(o, acc, depth=0):
    if depth > 6:
        return
    try:
        kids = list(o.Children)
    except:
        return
    for k in kids:
        if has_table(k):
            acc.append(k)
        else:
            scan(k, acc, depth + 1)


ld = None
cands = []
try:
    for a_ in list(ExtAPI.DataModel.Tree.ActiveObjects):
        if has_table(a_):
            cands.append(a_)
except:
    pass
if not cands:
    scan(ExtAPI.DataModel.Project.Model, cands)
if cands:
    ld = cands[0]
    P("(imported loads found: %s)" % ", ".join([S(c.Name) for c in cands]))
else:
    P("No Imported Load found in the model.")

if ld is not None:
    P("Selected: %s | type %s | id %s" % (S(ld.Name), S(ld.GetType().Name), S(ld.ObjectId)))
    P("")
    P("== dir(ld) members containing coordinate / projection / system ==")
    for nm in dir(ld):
        low = nm.lower()
        if ("coordinate" in low or "projection" in low) and not nm.startswith("_"):
            try:
                v = getattr(ld, nm)
                kind = "method" if callable(v) else "value"
                P("  %-40s %-7s %s" % (nm, kind, "" if callable(v) else S(v)))
            except Exception as e:
                P("  %-40s ERROR %s" % (nm, S(e)[:80]))

    P("")
    P("== ld.Properties (all Details rows) ==")
    props = []
    try:
        props = list(ld.Properties)
    except Exception as e:
        P("  ld.Properties not iterable: %s" % S(e))
    for p in props:
        row = []
        for a in ("Name", "InternalName", "Caption", "DisplayName"):
            try:
                row.append("%s=%s" % (a, S(getattr(p, a))))
            except:
                pass
        try:
            row.append("Value=%s" % S(p.Value))
        except Exception as e:
            row.append("Value=ERR")
        try:
            row.append("ReadOnly=%s" % S(p.ReadOnly))
        except:
            pass
        try:
            row.append("Visible=%s" % S(p.Visible))
        except:
            pass
        try:
            di = list(p.DropDownItems)
            row.append("Items=%s" % ([S(x) for x in di][:12]))
        except:
            pass
        P("  " + " | ".join(row))

    P("")
    P("== coordinate systems in the model ==")
    try:
        for o in list(ExtAPI.DataModel.Project.Model.CoordinateSystems.Children):
            P("  %s | id %s | type %s | CoordinateSystemType=%s" % (
                S(o.Name), S(o.ObjectId), S(o.GetType().Name),
                S(getattr(o, "CoordinateSystemType", "?"))))
    except Exception as e:
        P("  error: %s" % S(e))

    # ---- set tests (originals are restored)
    P("")
    P("== set tests ==")
    cs_objs = []
    try:
        cs_objs = [o for o in list(ExtAPI.DataModel.Project.Model.CoordinateSystems.Children)
                   if "global" not in S(o.Name).lower()]
    except:
        pass

    def getv(target, how):
        if how[0] == "attr":
            return getattr(target, how[1])
        return how[1].Value

    def setv(target, how, v):
        if how[0] == "attr":
            setattr(target, how[1], v)
        else:
            how[1].Value = v

    targets = []
    for nm in dir(ld):
        low = nm.lower()
        if ("coordinatesystem" in low or "projection" in low) and not nm.startswith(("_", "Get", "Set")):
            try:
                if not callable(getattr(ld, nm)):
                    targets.append(("attr", nm))
            except:
                pass
    for p in props:
        try:
            cap = S(p.Caption).lower()
        except:
            cap = ""
        if "coordinate system" in cap or "projection" in cap:
            targets.append(("prop", p))

    for how in targets:
        label = how[1] if how[0] == "attr" else "Properties[%s]" % S(getattr(how[1], "Caption", "?"))
        P("-- %s (%s)" % (label, how[0]))
        try:
            orig = getv(ld, how)
        except Exception as e:
            P("   cannot read: %s" % S(e)[:120])
            continue
        P("   original = %s (python type %s)" % (S(orig), type(orig).__name__))
        tries = []
        for o in cs_objs[:1]:
            tries.append(("object", o))
            tries.append(("ObjectId", o.ObjectId))
            tries.append(("Name", o.Name))
        tries.append(("'Source Coordinate System'", "Source Coordinate System"))
        tries.append(("'Normal To Plane'", "Normal To Plane"))
        tries.append(("None", None))
        for tn, v in tries:
            try:
                setv(ld, how, v)
                try:
                    back = getv(ld, how)
                except Exception as e2:
                    back = "read-back error " + S(e2)[:60]
                P("   set %-28s -> OK, now reads: %s" % (tn, S(back)))
            except Exception as e:
                P("   set %-28s -> FAILED: %s" % (tn, S(e)[:100].replace("\n", " ")))
        try:
            setv(ld, how, orig)
            P("   restored -> %s" % S(getv(ld, how)))
        except Exception as e:
            P("   could not restore: %s" % S(e)[:100])

text = "\r\n".join(out)
try:
    f = open(os.path.join(os.environ.get("TEMP", "."), "cs_probe_report.txt"), "w")
    f.write(text.encode("utf-8"))
    f.close()
except:
    pass
try:
    Clipboard.SetText(text)
except:
    pass
form = Form()
form.Text = "cs_probe report (also copied to the clipboard)"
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
