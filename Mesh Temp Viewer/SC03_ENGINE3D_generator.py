# -*- coding: utf-8 -*-
import sys, math, random
sys.path.insert(0, "/home/claude/gen2")
import engmod
from PIL import Image, ImageDraw
class Rec(object):
    def __init__(s): s.polys = []
    def poly(s, pts, col, mesh=True, g=8): s.polys.append((list(pts), col, mesh))
    def rect(s, x0, x1, r0, r1, col, **k): s.poly([(x0,r0),(x1,r0),(x1,r1),(x0,r1)], col, **k)
    def skin(s, pts, t, col, **k):
        up = [(x, r+t) for x, r in pts]; lo = [(x, r) for x, r in pts]; s.poly(up + lo[::-1], col, **k)
    def disk(s, x0, w, ri, ro, col, thick=1.0, rim_ext=0):
        Hh = ro - ri; a = .5 - .16*thick; b = .5 + .16*thick
        s.poly([(x0,ri),(x0+w,ri),(x0+w,ri+.22*Hh),(x0+w*b,ri+.45*Hh),(x0+w*b,ro-.25*Hh),(x0+w,ro-.15*Hh),(x0+w+rim_ext,ro),
                (x0-rim_ext,ro),(x0,ro-.15*Hh),(x0+w*a,ro-.25*Hh),(x0+w*a,ri+.45*Hh),(x0,ri+.22*Hh)], col)
    def blade(s, x, w, r0, r1, col, sweep=0.0, tip=0.7): s.poly([(x,r0),(x+w,r0),(x+w*tip+sweep+ w*(1-tip)*.4,r1),(x+sweep,r1)], col)
    def vane(s, x, w, r0, r1, col, lean=0): s.poly([(x,r0),(x+w,r0),(x+w*.7+lean,r1),(x+lean,r1)], col)
    def bearing(s, x, r, col="bearing"): s.rect(x-16, x+16, r-12, r+12, col)
    def save(s, n): pass
engmod.Img = Rec
engmod.stages.__globals__["Img"] = Rec
im = engmod.Cc()
P = im.polys
# ---- names / components / materials ----
cnt = {}
def nm(base):
    cnt[base] = cnt.get(base, 0) + 1; return "%s_%d" % (base, cnt[base])
rows = []   # (name, component, material)
for pts, col, mesh in P:
    xc = sum(p[0] for p in pts)/len(pts); rc = sum(p[1] for p in pts)/len(pts)
    if col == "spinner": b, c, m = "SPINNER", "FAN", "Ti64"
    elif col == "fandisk": b, c, m = "FAN_DISK", "FAN", "Ti64"
    elif col == "fanblade": b, c, m = "FAN_BLADE", "FAN", "Ti64"
    elif col == "stator":
        if xc < 560: b, c, m = ("FAN_STATOR" if mesh else "FAN_SHROUD"), "FAN", "Ti64"
        else: b, c, m = ("HPC_STATOR" if mesh else "HPC_SHROUD"), "HPC", "INC718A"
    elif col == "hpc_disk": b, c, m = ("HPC_DISK" if mesh else "HPC_DRUM"), "HPC", "INC718A"
    elif col == "hpc_blade": b, c, m = "HPC_BLADE", "HPC", "Ti64"
    elif col == "dome": b, c, m = ("COMB_DOME" if xc < 1200 else "AB_MOUNT"), ("COMBUSTOR" if xc < 1200 else "AFTERBURNER"), "Hastelloy_X"
    elif col == "liner_c": b, c, m = "COMB_LINER", "COMBUSTOR", "Hastelloy_X"
    elif col == "comb_case":
        (b, c) = (("COMB_CASE", "COMBUSTOR") if xc < 1440 else ("AB_CASE", "AFTERBURNER")); m = "INC718B"
    elif col == "hpt_disk": b, c, m = "HPT_DISK", "TURBINE", "INC718B"
    elif col == "hpt_blade": b, c, m = "HPT_BLADE", "TURBINE", "Hastelloy_X"
    elif col == "lpt_disk": b, c, m = "LPT_DISK", "TURBINE", "INC718A"
    elif col == "lpt_blade": b, c, m = "LPT_BLADE", "TURBINE", "Hastelloy_X"
    elif col == "ngv":
        if xc < 1300: b, c, m = "TURBINE_NGV", "TURBINE", "Hastelloy_X"
        else: b, c, m = "AB_FLAMEHOLDER", "AFTERBURNER", "Hastelloy_X"
    elif col == "bearing": b, c, m = "BEARING", "SHAFTS", "M50"
    elif col == "shaft_lp": b, c, m = "LP_SHAFT", "SHAFTS", "INC718A"
    elif col == "shaft_hp": b, c, m = "HP_SHAFT", "SHAFTS", "INC718A"
    elif col == "nacelle":
        b, c, m = (("NACELLE", "CASINGS", "Ti64") if xc < 1100 else ("NOZZLE_FLAP", "NOZZLE", "Hastelloy_X"))
    elif col == "case":
        if xc < 700: b, c, m = "FAN_CASE", "CASINGS", "Ti64"
        elif xc < 1000: b, c, m = "HPC_CASE", "CASINGS", "INC718B"
        elif xc < 1800: b, c, m = "BYPASS_DUCT", "CASINGS", "Ti64"
        else: b, c, m = "NOZZLE_FLAP", "NOZZLE", "Hastelloy_X"
    elif col == "splitter": b, c, m = "SPLITTER", "CASINGS", "Ti64"
    elif col == "liner": b, c, m = "AB_LINER", "AFTERBURNER", "Hastelloy_X"
    elif col == "cone": b, c, m = ("TAILCONE" if xc < 1800 else "NOZZLE_PLUG"), "NOZZLE", "Hastelloy_X"
    else: b, c, m = col.upper(), "OTHER", "INC718A"
    rows.append((nm(b), c, m))
# ---- raster ----
CELL = 8.0; S = 0.5          # px per cell, mm per px
XMAX = 2400; RMAX = 700
nx, nr = int(XMAX/CELL), int(RMAX/CELL)
img = Image.new("I", (nx, nr), 0); dr = ImageDraw.Draw(img)
for k, (pts, col, mesh) in enumerate(P, 1):
    dr.polygon([(x/CELL, (RMAX - r)/CELL) for x, r in pts], fill=k)
pix = img.load()
cell = {}
for j in range(nr):
    for i in range(nx):
        v = pix[i, j]
        if v: cell[(i, nr - 1 - j)] = v     # j radial index from axis
used = sorted(set(cell.values()))
# renumber by order of the polygons, keep only present
dom_of = {old: n for n, old in enumerate(used, 1)}
nodes = {}
for (i, j) in cell:
    for di in (0, 1):
        for dj in (0, 1): nodes.setdefault((i+di, j+dj), 0)
keys = sorted(nodes.keys(), key=lambda t: (t[1], t[0]))
random.seed(3)
nid = 1000; ids = {}
for kk in keys:
    nid += random.randint(1, 9); ids[kk] = nid
def E(v, d): return ("%." + str(d) + "E") % v
def Pad(s, w): return s if len(s) >= w else " " * (w - len(s)) + s
def G(v, d):
    if v == 0: return "0"
    s = ("%." + str(d) + "g") % v
    if "e" in s:
        m, e = s.split("e"); sg = "-" if e[0] == "-" else "+"; e = e.lstrip("+-");
        return m + "e" + sg + e.zfill(2)
    return s
def fix(s):  # python E -> C# style "E+00"
    return s
import os
os.makedirs('/tmp/ex6', exist_ok=True)
# prt
comps = {}
with open("/tmp/ex6/SC03_ENGINE3D.prt", "w", newline="") as w:
    nl = "\r\n"
    w.write("ANALYSIS SUMMARY" + nl + "  DOMAINS" + nl + "  -------" + nl + nl + "  Domain  Component  Material     Kinematics                    Name" + nl + nl)
    for old in used:
        name, c, m = rows[old-1]
        comps.setdefault(c, len(comps) + 1)
        w.write(str(dom_of[old]).rjust(6) + " " + str(comps[c]).rjust(7) + "      " + m.ljust(12) + " " + "Axisymmetric".ljust(28) + " " + name + nl)
    w.write(nl + "DOMAIN THICKNESSES AND SPEEDS" + nl)
    for d in range(1, len(used)+1): w.write(str(d).rjust(6) + "   5.53*12" + nl)
    w.write(nl + "MASS PROPERTIES" + nl + nl)
# fields
def lerp(tab, x):
    if x <= tab[0][0]: return tab[0][1]
    for (x0, v0), (x1, v1) in zip(tab, tab[1:]):
        if x <= x1: return v0 + (v1-v0)*(x-x0)/(x1-x0)
    return tab[-1][1]
TG = [(0,15),(300,20),(600,60),(900,330),(1000,900),(1150,1250),(1300,1000),(1440,850),(1500,1500),(2000,1350),(2300,900)]
RC = [(0,300),(600,250),(1000,215),(1400,245),(1900,255),(2300,200)]
digits = 7
def temp(xp, rp):
    tg = lerp(TG, xp); rc = lerp(RC, xp)
    w = 0.30 + 0.55*min(1.0, (rp/max(rc,1.0)))**2
    if rp > rc + 25: w = 0.12
    return 20 + (tg - 20)*min(w, 0.95)

steps = 2; frac = [0.0, 1.0]; rpm = [0, 12000]; tm = [0, 240]
NA = 25; ANG0, ANG1 = 0.0, 280.0
loc = dict((kk, n) for n, kk in enumerate(keys))
rows3 = []
for kk in keys:
    xp, rp = kk[0]*CELL, kk[1]*CELL
    rows3.append((xp, rp, temp(xp, rp)))
NL = len(rows3); nn = NL*NA; nl = "\r\n"
angs = [math.radians(ANG0 + (ANG1-ANG0)*a/(NA-1)) for a in range(NA)]
cells = sorted(cell, key=lambda t: (t[1], t[0]))
ne = len(cells)*(NA-1)
with open("/tmp/ex6/SC03_ENGINE3D.mesh", "w", newline="") as w:
    w.write("25 0 0 1 0 0 0 0 0" + nl + "No job title is available" + nl + "26 0 0 1 %d %d 0 0" % (nn, ne) + nl + " 2.0A" + nl)
    n = 0
    for a in angs:
        for xp, rp, t in rows3:
            n += 1; r = rp*S
            w.write(" 1 %d 0 2 0 0 0 0 0%s %s %s %s%s 1G 6 0 0 000000%s" % (n, nl, E(xp*S, 9), E(r*math.cos(a), 9), E(r*math.sin(a), 9), nl, nl))
    e = 0
    for a in range(NA-1):
        for (i, j) in cells:
            e += 1
            b = [loc[(i, j)], loc[(i+1, j)], loc[(i+1, j+1)], loc[(i, j+1)]]
            ids8 = [a*NL + q + 1 for q in b] + [(a+1)*NL + q + 1 for q in b]
            w.write(" 2 %d 185 %d 0 0 0 0 0%s 8 3 3 0 0.0E+00 0.0E+00 0.0E+00%s %s%s" % (e, dom_of[cell[(i, j)]], nl, nl, " ".join(str(x) for x in ids8), nl))
with open("/tmp/ex6/SC03_ENGINE3D.temp", "w", newline="") as wt, open("/tmp/ex6/SC03_ENGINE3D.disp", "w", newline="") as wd:
    for s_ in range(steps):
        wt.write("TEMPERATURES" + nl + "CASE=" + str(s_+1).rjust(6) + nl + "NODE= %d" % nn + nl + "TIME=" + ("%.4f" % tm[s_]).rjust(10) + nl + "RPM =" + ("%.5f" % rpm[s_]).rjust(10) + nl + "NODE TEMPERATURE (DEGREES C)" + nl)
        wd.write("DEFLECTIONS" + nl + "CASE=" + str(s_+1).rjust(6) + nl + "NODE= " + str(nn).rjust(10) + nl + "TIME=" + ("%.5f" % tm[s_]).rjust(10) + nl + "RPM =" + ("%.5f" % rpm[s_]).rjust(10) + nl + "NODE UX UY UZ TX TY TZ" + nl)
        n = 0
        for a in angs:
            ca, sa = math.cos(a), math.sin(a)
            for xp, rp, t0 in rows3:
                n += 1; t = 20 + frac[s_]*(t0-20); rmm, xmm = rp*S, xp*S
                ur = rmm*1.3e-5*(t-20) + 2.0e-5*rmm*(rpm[s_]/1000.0)**2*(0.6 + 0.4*math.sin(xp/300.0))
                ux = (xmm-300)*0.5e-5*(t-20)
                wt.write(Pad(str(n), 18) + " " + Pad(G(t, 7), 12) + nl)
                wd.write(Pad(str(n), 18) + " " + Pad(E(ux, 6), 12) + " " + Pad(E(ur*ca, 6), 12) + " " + Pad(E(ur*sa, 6), 12) + " 0.0d0 0.0d0 0.0d0" + nl)
print("3d nodes", nn, "elems", ne, "domains", len(used))
