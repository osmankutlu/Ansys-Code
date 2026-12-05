# wb_probe.py - run in WORKBENCH: File > Scripting > Run Script File...
# Looks for a FAST way to read the schematic letter (A, B, AD ...) of a system.
# Report: %TEMP%\wb_probe_report.txt (also shown in a window and copied to the clipboard).
import os
import re
import time
import clr
clr.AddReference("System.Windows.Forms")
clr.AddReference("System.Drawing")
from System.Windows.Forms import Form, TextBox, DockStyle, ScrollBars, Clipboard
from System.Drawing import Size, Font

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


def letter_of(sysobj):
    r = ACT.InitializeAndGenerateTaskCoordinates(sysobj.Components[0])
    raw = r
    if not isinstance(r, basestring):
        try:
            r = list(r)[0]
        except Exception:
            pass
    m = re.match(r"[A-Z]+", str(r).strip())
    return (m.group(0) if m else ""), raw


allsys = list(GetAllSystems())
P("systems: %d" % len(allsys))
P("")
P("== names in GetAllSystems() order ==")
P(", ".join([S(s.Name) for s in allsys]))

P("")
P("== current method: letter per system with timing (first 6 systems) ==")
for s in allsys[:6]:
    t0 = time.time()
    try:
        l, raw = letter_of(s)
        P("  %-8s -> %-3s  raw=%s  (%.2f s)" % (S(s.Name), l, S(raw)[:80], time.time() - t0))
    except Exception as e:
        P("  %-8s -> ERROR %s" % (S(s.Name), S(e)[:80]))

s = allsys[min(5, len(allsys) - 1)]
P("")
P("== members of a system object (%s) ==" % S(s.Name))
for a in dir(s):
    if a.startswith("_"):
        continue
    try:
        v = getattr(s, a)
        if callable(v):
            P("  method %s" % a)
        else:
            P("  %-28s = %s" % (a, S(v)[:100]))
    except Exception as e:
        P("  %-28s ERR %s" % (a, S(e)[:50]))

try:
    c = s.Components[0]
    P("")
    P("== members of Components[0] (%s) ==" % S(c.Name))
    for a in dir(c):
        if a.startswith("_"):
            continue
        try:
            v = getattr(c, a)
            if callable(v):
                P("  method %s" % a)
            else:
                P("  %-28s = %s" % (a, S(v)[:100]))
        except Exception as e:
            P("  %-28s ERR %s" % (a, S(e)[:50]))
except Exception as e:
    P("Components[0] error: %s" % S(e))

P("")
P("== ACT members with coordinate / id / system ==")
for a in dir(ACT):
    low = a.lower()
    if ("coordinate" in low or "schematic" in low or "systemid" in low) and not a.startswith("_"):
        P("  " + a)

P("")
P("== zero-argument candidates on the system / component (name contains id, coord, letter, label, position) ==")
for tag, obj in (("system", s), ("component", s.Components[0])):
    for a in dir(obj):
        low = a.lower()
        if a.startswith("_"):
            continue
        if any(k in low for k in ("coord", "letter", "label", "position", "schematicid", "systemid", "getid")):
            try:
                v = getattr(obj, a)
                if callable(v):
                    t0 = time.time()
                    try:
                        r = v()
                        P("  %s.%s() -> %s (%.2f s)" % (tag, a, S(r)[:80], time.time() - t0))
                    except Exception as e:
                        P("  %s.%s() -> needs args / error: %s" % (tag, a, S(e)[:60]))
                else:
                    P("  %s.%s = %s" % (tag, a, S(v)[:80]))
            except Exception as e:
                pass

text = "\r\n".join(out)
try:
    f = open(os.path.join(os.environ.get("TEMP", "."), "wb_probe_report.txt"), "w")
    f.write(text.encode("utf-8"))
    f.close()
except:
    pass
try:
    Clipboard.SetText(text)
except:
    pass
form = Form()
form.Text = "wb_probe report (also copied to the clipboard)"
form.Size = Size(1000, 700)
tb = TextBox()
tb.Multiline = True
tb.ReadOnly = True
tb.ScrollBars = ScrollBars.Both
tb.WordWrap = False
tb.Dock = DockStyle.Fill
tb.Font = Font("Consolas", 9)
tb.Text = text
form.Controls.Add(tb)
form.ShowDialog()
