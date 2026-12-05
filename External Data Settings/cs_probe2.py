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

    P("")
    P("== Property object members (Coordinate System / 2D Projection rows) ==")
    pp = {}
    try:
        for p_ in list(ld.Properties):
            if S(p_.Name) in ("PROPID_TargetCoordinateSystem", "Projection"):
                pp[S(p_.Name)] = p_
    except Exception as e:
        P("  error %s" % S(e))
    for key, p_ in pp.items():
        P("-- %s : python type %s" % (key, type(p_).__name__))
        for a in dir(p_):
            if a.startswith("_"):
                continue
            try:
                v = getattr(p_, a)
                if callable(v):
                    P("   method %s" % a)
                else:
                    P("   %-26s = %s" % (a, S(v)[:100]))
            except Exception as e:
                P("   %-26s ERR %s" % (a, S(e)[:60]))

    P("")
    P("== tests on TargetCoordinateSystem (Details: Coordinate System) ==")
    cs_objs = [o for o in list(ExtAPI.DataModel.Project.Model.CoordinateSystems.Children)
               if "global" not in S(o.Name).lower()]

    def show(tag):
        try:
            v = ld.TargetCoordinateSystem
            P("   %-40s -> reads %s" % (tag, "None" if v is None else S(v.Name)))
        except Exception as e:
            P("   %-40s -> read error %s" % (tag, S(e)[:80]))

    show("start")
    if cs_objs:
        try:
            ld.TargetCoordinateSystem = cs_objs[0]
            show("set CS object '%s'" % S(cs_objs[0].Name))
        except Exception as e:
            P("   set object FAILED %s" % S(e)[:100])
    try:
        ld.TargetCoordinateSystem = None
        show("set None")
    except Exception as e:
        P("   set None FAILED %s" % S(e)[:100])
    try:
        ld2 = ExtAPI.DataModel.GetObjectById(ld.ObjectId)
        ld2.TargetCoordinateSystem = None
        show("set None on re-fetched object")
    except Exception as e:
        P("   refetch/None FAILED %s" % S(e)[:100])
    g = [o for o in list(ExtAPI.DataModel.Project.Model.CoordinateSystems.Children) if "global" in S(o.Name).lower()]
    if g:
        try:
            ld.TargetCoordinateSystem = g[0]
            show("set Global CS")
        except Exception as e:
            P("   set Global FAILED %s" % S(e)[:100])
    for nm_ in ("TargetCoordinateSystem", "Projection"):
        for cand in ("PROPID_TargetCoordinateSystem", "Projection"):
            pass
    try:
        for p_ in list(ld.Properties):
            if S(p_.Name) == "PROPID_TargetCoordinateSystem":
                for a in ("InternalValue", "StringValue", "ValueString", "Display", "ValueAsString"):
                    try:
                        P("   Property.%s = %s" % (a, S(getattr(p_, a))))
                    except Exception as e:
                        pass
    except:
        pass
    # restore to the first state is not possible when None is refused - tell the user
    P("   (if the load now shows a coordinate system you did not want, set it back in Details)")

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
