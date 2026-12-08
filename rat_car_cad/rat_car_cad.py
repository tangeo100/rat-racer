"""Parametric CAD for the rat car (CadQuery). Units: mm. X forward, Y left, Z up.

Run:  python rat_car_cad.py   -> writes STEP/STL for each part, an assembly STEP,
and prints a fit check. Edit the PARAMETERS block when you have real parts.
"""
import math, os, sys
import cadquery as cq

V = cq.Vector
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"

# ----------------------------- PARAMETERS ---------------------------------
WALL = 2.4                      # shell wall
Z0 = 29.5                       # top of chassis plate (shell starts here)
PLATE_T = 3.0                   # plate thickness (z 26.5 .. 29.5)
N_SUPER = 2.5                   # section squareness (2 = ellipse)
# (x, half-width, height above Z0) of shell cross-sections
STATIONS = [(-100, 30, 26), (-92, 44, 38), (-70, 52, 50), (-40, 52, 58),
            (0, 52, 58), (30, 48, 56), (50, 40, 50), (66, 38, 47),
            (82, 38, 42), (98, 36, 36), (112, 34, 32)]

# Drive: N20 gearmotors + 43 mm wheels
WHEEL_D, WHEEL_W, WHEEL_Y, AXLE_X = 43.0, 12.0, 37.0, -15.0
MOTOR_W, MOTOR_H, MOTOR_LEN, MOTOR_Y0 = 12.0, 10.0, 24.0, 3.0
# Electronics (dummies for fit checking)
PI = dict(size=(85, 56, 17), x=-12.0, standoff=6.0)      # Pi 4 / Pi 5
PI_HOLES = [(-39, -24.5), (-39, 24.5), (19, -24.5), (19, 24.5)]
DRIVER = dict(size=(20, 20, 4), x=41.0)
BATT = dict(size=(77, 40, 20), x0=14.0, z0=6.0)          # under the plate
CASTER_X, CASTER_R = 98.0, 6.0
SONAR = dict(size=(15, 45, 20), x=101.0, zc=10.5)        # HC-SR04, z rel Z0
CAM = dict(size=(11.5, 25, 24), x0=74.0, zc=24.0)        # Pi camera module
# Nape switch + pad
NAPE_X, SW = 60.0, (12.0, 12.0, 7.3)                     # 12 mm tact switch
NAPE_HOLE = (28.0, 24.0)                                 # hole in shell
PAD_CLEAR = 0.4
# Food hopper + gate servo (SG90 lying on its side)
HOP_X0, HOP_X1, HOP_HALF_W, HOP_WALL = -97.0, -55.0, 12.6, 1.6
SLOPE_DEG, EXIT_W, EXIT_H = 20.0, 17.0, 12.0
GATE_XH = -83.8                                          # hinge x
SERVO = dict(body=(22.5, 22.7, 12.2), shaft_from_end=5.5)
LID_BOX = (-90.0, -62.0, 10.0)                           # x0, x1, half-width
LID_CLEAR = 0.35
# ----------------------------------------------------------------------------

def sp(v, p):
    return math.copysign(abs(v) ** p, v)

def section(x, w, h, n=48):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        pts.append(V(x, w * sp(math.cos(t), 2 / N_SUPER),
                     Z0 + h * sp(math.sin(t), 2 / N_SUPER)))
    return cq.Wire.assembleEdges([cq.Edge.makeSpline(pts, periodic=True)])

def loft(shrink=0.0):
    st = []
    last = len(STATIONS) - 1
    for i, (x, w, h) in enumerate(STATIONS):
        xx = x + shrink if i == 0 else x - shrink if i == last else x
        st.append(section(xx, w - shrink, h - shrink))
    return cq.Solid.makeLoft(st, False)

def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

def cyl(r, h, x, y, z, d):
    return cq.Solid.makeCylinder(r, h, V(x, y, z), V(*d))

def width_at(x):
    xs = [s[0] for s in STATIONS]
    for (xa, wa, ha), (xb, wb, hb) in zip(STATIONS, STATIONS[1:]):
        if xa <= x <= xb:
            t = (x - xa) / (xb - xa)
            return wa + t * (wb - wa), ha + t * (hb - ha)
    raise ValueError(x)

outer, inner = loft(0), loft(WALL)
inner_clear = loft(WALL + 0.8)          # hopper conforms to this
ZP0 = Z0 - PLATE_T

# ------------------------------ plate -------------------------------------
plate = outer.intersect(box(-200, 200, -100, 100, ZP0, Z0))
for sgn in (1, -1):  # wheel notches
    y0, y1 = (29, 100) if sgn > 0 else (-100, -29)
    plate = plate.cut(box(AXLE_X - 26, AXLE_X + 26, y0, y1, ZP0 - 1, Z0 + 1))
    # motor cradles under the plate (motor body slides in along Y)
    ya, yb = (4, 26) if sgn > 0 else (-26, -4)
    cradle = box(AXLE_X - 8.1, AXLE_X + 8.1, ya, yb, 12.0, ZP0)
    pocket = box(AXLE_X - MOTOR_W / 2 - 0.15, AXLE_X + MOTOR_W / 2 + 0.15,
                 ya - 1, yb + 1, 21.5 - MOTOR_H / 2 - 0.15, ZP0)
    plate = plate.fuse(cradle).cut(pocket)
    # cradle screw holes
    for dx in (-6.5, 6.5):
        plate = plate.cut(cyl(1.1, 8, AXLE_X + dx, (ya + yb) / 2, 13, (0, 0, 1)))
# Pi standoffs (printed with the plate), pilot holes
for dx, dy in PI_HOLES:
    x, y = PI["x"] + dx, dy
    plate = plate.fuse(cyl(2.75, PI["standoff"], x, y, Z0, (0, 0, 1)))
    plate = plate.cut(cyl(1.1, PI["standoff"] + 1, x, y, Z0 + 0.5, (0, 0, 1)))
# camera post (x 71..74) with 4 M2 pilot holes (21 x 12.5 pattern)
CAM_ZC = Z0 + CAM["zc"]
post = box(71, 74, -14, 14, Z0, CAM_ZC + 14)
for dy in (-10.5, 10.5):
    for dz in (-6.25, 6.25):
        post = post.cut(cyl(1.0, 4, 70.5, dy, CAM_ZC + dz, (1, 0, 0)))
plate = plate.fuse(post)
# shell screw posts + clearance holes in plate
SCREWS = [(-65, 1), (-65, -1), (30, 1), (30, -1), (60, 1), (60, -1)]
posts = None
for x, s in SCREWS:
    w, _ = width_at(x)
    y = s * (w - WALL - 4.0)
    plate = plate.cut(cyl(1.4, 6, x, y, ZP0 - 1, (0, 0, 1)))
    p = cyl(3.5, 12, x, y, Z0, (0, 0, 1)).fuse(
        box(x - 2, x + 2, min(y, s * w), max(y, s * w), Z0, Z0 + 12))
    p = p.cut(cyl(1.1, 10, x, y, Z0 + 1, (0, 0, 1)))
    posts = p if posts is None else posts.fuse(p)
posts = posts.intersect(outer)
# battery strap slots, wire pass
for x in (25, 80):
    for s in (-1, 1):
        plate = plate.cut(box(x - 5, x + 5, s * 23 - 1.5, s * 23 + 1.5, ZP0 - 1, Z0 + 1))
# caster bracket mounting holes (generic 2 x M3)
for dy in (-12, 12):
    plate = plate.cut(cyl(1.6, 6, CASTER_X, dy, ZP0 - 1, (0, 0, 1)))

# ------------------------------ shell -------------------------------------
shell = outer.cut(inner).intersect(box(-200, 200, -100, 100, Z0, Z0 + 200))
shell = shell.fuse(posts)
# nape opening, refill opening
nx = NAPE_X
shell = shell.cut(box(nx - NAPE_HOLE[0] / 2, nx + NAPE_HOLE[0] / 2,
                      -NAPE_HOLE[1] / 2, NAPE_HOLE[1] / 2, Z0 + 20, Z0 + 100))
lx0, lx1, lhw = LID_BOX
lid_cut = box(lx0 - LID_CLEAR, lx1 + LID_CLEAR, -lhw - LID_CLEAR, lhw + LID_CLEAR,
              Z0 + 20, Z0 + 100)
shell = shell.cut(lid_cut)
# camera window, sonar holes, rear exit slot
CAM_LENS_Z = CAM_ZC
shell = shell.cut(cyl(6.5, 40, CAM["x0"] + CAM["size"][0], 0, CAM_LENS_Z, (1, 0, 0)))
for s in (-1, 1):
    shell = shell.cut(cyl(8.3, 20, 100, s * 13.0, Z0 + SONAR["zc"], (1, 0, 0)))
shell = shell.cut(box(-102, -96, -(EXIT_W + 2) / 2, (EXIT_W + 2) / 2,
                      Z0 + 2.4, Z0 + 3 + EXIT_H + 1))

# ------------------------------ nape pad ----------------------------------
hx0, hx1 = nx - NAPE_HOLE[0] / 2 + PAD_CLEAR, nx + NAPE_HOLE[0] / 2 - PAD_CLEAR
hy = NAPE_HOLE[1] / 2 - PAD_CLEAR
plug_box = box(hx0, hx1, -hy, hy, Z0 + 20, Z0 + 100)
raised = outer.translate(V(0, 0, 2.0))
lowered_inner = inner.translate(V(0, 0, -0.6))
pad = raised.intersect(plug_box).cut(lowered_inner)
SW_TOP = Z0 + 36.0 - 1.0                                  # 1 mm pre-travel
FL_Z0, FL_Z1 = Z0 + 36.0, Z0 + 37.6
pad = pad.fuse(box(nx - 11, nx + 11, -14, 14, FL_Z0, FL_Z1))   # retained in Y by lips
pad = pad.fuse(box(nx - 10.5, nx + 10.5, -hy + 2, hy - 2, FL_Z1 - 0.1, Z0 + 44.0))
# ------------------------------ nape tower --------------------------------
tower = box(nx - 9, nx + 9, -9, 9, Z0, SW_TOP - SW[2])
tower = tower.cut(box(nx - SW[0] / 2 - 0.2, nx + SW[0] / 2 + 0.2,
                      -SW[1] / 2 - 0.2, SW[1] / 2 + 0.2, SW_TOP - SW[2] - 3, SW_TOP - SW[2] + 1))
tower = tower.cut(box(nx - 3, nx + 3, -12, 12, SW_TOP - SW[2] - 3, SW_TOP - SW[2] - 0.5))
# ------------------------------ lid ---------------------------------------
lid_box = box(lx0, lx1, -lhw, lhw, Z0 + 20, Z0 + 100)
lid = outer.cut(inner).intersect(lid_box)

# ------------------------------ hopper ------------------------------------
Z_H = Z0 + 3 + EXIT_H + 1.0                               # hinge height
hop = box(HOP_X0, HOP_X1, -HOP_HALF_W, HOP_HALF_W, Z0, Z0 + 100).intersect(inner_clear)
cav_x0, cav_x1 = HOP_X0 + HOP_WALL, HOP_X1 - HOP_WALL
cav_hw = HOP_HALF_W - HOP_WALL
cav = box(cav_x0, cav_x1, -cav_hw, cav_hw, Z0 + 3, Z0 + 100)
wx0 = GATE_XH + 1.3
rise = (cav_x1 - wx0) * math.tan(math.radians(SLOPE_DEG))
wedge = (cq.Workplane("XZ").polyline([(wx0, Z0 + 3), (cav_x1, Z0 + 3),
                                      (cav_x1, Z0 + 3 + rise)]).close()
         .extrude(-2 * cav_hw).translate(V(0, -cav_hw, 0)).val())
hop = hop.cut(cav.cut(wedge))
hop = hop.cut(box(HOP_X0 - 1, cav_x0 + 0.1, -EXIT_W / 2, EXIT_W / 2, Z0 + 3, Z0 + 3 + EXIT_H))
hop = hop.cut(cyl(3.9, 4, GATE_XH, cav_hw - 0.5, Z_H, (0, 1, 0)))   # shaft hole
# servo side pad (flat landing for the SG90 body) and screw ears
sv_x0 = GATE_XH - SERVO["shaft_from_end"]
hop = hop.fuse(box(sv_x0 - 1, sv_x0 + SERVO["body"][0] + 1, HOP_HALF_W - 0.2,
                   HOP_HALF_W + 1.0, Z_H - 8.5, Z_H + 8.5).cut(
    cyl(3.9, 6, GATE_XH, HOP_HALF_W - 1, Z_H, (0, 1, 0))))
hop = hop.intersect(inner_clear.fuse(box(-200, 200, 0, 100, Z0, Z0 + 20)))
# ------------------------------ gate flap ---------------------------------
flap = box(GATE_XH - 1.2, GATE_XH + 1.2, -(cav_hw - 0.4), cav_hw - 0.4, Z_H - EXIT_H + 0.4, Z_H - 0.5)
flap = flap.fuse(cyl(3.5, 3.6, GATE_XH, 8.0, Z_H, (0, 1, 0)))
flap = flap.fuse(box(GATE_XH - 3.5, GATE_XH + 3.5, 8.0, 10.9, Z_H - 3.5, Z_H - 0.5))
flap = flap.cut(cyl(1.2, 5, GATE_XH, 8.0, Z_H, (0, 1, 0)))           # horn screw

PRINTED = dict(plate=plate, shell=shell, nape_pad=pad, nape_tower=tower,
               refill_lid=lid, hopper=hop, gate_flap=flap)

# ------------------------- reference (non-printed) ------------------------
REF = {}
REF["pi"] = box(PI["x"] - 42.5, PI["x"] + 42.5, -28, 28, Z0 + PI["standoff"],
                Z0 + PI["standoff"] + PI["size"][2] - 6)
REF["driver"] = box(DRIVER["x"] - 10, DRIVER["x"] + 10, -10, 10, Z0, Z0 + DRIVER["size"][2])
REF["battery"] = box(BATT["x0"], BATT["x0"] + BATT["size"][0], -20, 20,
                     BATT["z0"], BATT["z0"] + BATT["size"][2])
REF["caster"] = cq.Solid.makeSphere(CASTER_R, V(CASTER_X, 0, CASTER_R), V(0, 0, 1)) \
    .fuse(box(CASTER_X - 8, CASTER_X + 8, -8, 8, 2 * CASTER_R - 1, ZP0))
sx = SONAR["x"] - SONAR["size"][0] / 2
REF["sonar"] = box(sx, sx + SONAR["size"][0], -SONAR["size"][1] / 2, SONAR["size"][1] / 2,
                   Z0 + SONAR["zc"] - 10, Z0 + SONAR["zc"] + 10)
REF["camera"] = box(CAM["x0"], CAM["x0"] + CAM["size"][0], -12.5, 12.5,
                    CAM_ZC - 12, CAM_ZC + 12)
REF["nape_switch"] = box(nx - 6, nx + 6, -6, 6, SW_TOP - SW[2], SW_TOP)
REF["servo"] = box(sv_x0, sv_x0 + SERVO["body"][0], HOP_HALF_W + 1.0,
                   HOP_HALF_W + 1.0 + SERVO["body"][1], Z_H - 6.1, Z_H + 6.1)
for s in (-1, 1):
    y0, y1 = (MOTOR_Y0, MOTOR_Y0 + MOTOR_LEN) if s > 0 else (-(MOTOR_Y0 + MOTOR_LEN), -MOTOR_Y0)
    REF[f"motor_{'L' if s > 0 else 'R'}"] = box(AXLE_X - MOTOR_W / 2, AXLE_X + MOTOR_W / 2,
                                               y0, y1, 21.5 - MOTOR_H / 2, 21.5 + MOTOR_H / 2)
    REF[f"wheel_{'L' if s > 0 else 'R'}"] = cyl(WHEEL_D / 2, WHEEL_W, AXLE_X,
                                               s * WHEEL_Y - WHEEL_W / 2, 21.5, (0, 1, 0))

# ------------------------------ checks ------------------------------------
def vol(s):
    return s.Volume()

def overlap(a, b):
    try:
        return vol(a.intersect(b))
    except Exception:
        return float("nan")

def run_checks():
    print("== validity / volume (mm^3)")
    for k, s in {**PRINTED, **REF}.items():
        print(f"  {k:12s} valid={s.isValid()} vol={vol(s):10.0f}")
    # shell is attached to plate with screws, so touching is expected, overlap isn't
    pairs = []
    parts = {**PRINTED, **REF}
    allowed = {  # pairs that are meant to overlap or are intentionally fused
        ("plate", "shell"), ("shell", "refill_lid"), ("shell", "nape_pad"),
    }
    names = list(parts)
    print("== interferences (> 1 mm^3)")
    bad = 0
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (a, b) in allowed or (b, a) in allowed:
                continue
            if a in REF and b in REF:
                continue
            o = overlap(parts[a], parts[b])
            if o != o or o > 1.0:
                print(f"  {a} x {b}: {o:.1f}")
                bad += 1
    print(f"  total flagged: {bad}")
    print("== extra")
    print(f"  shell/plate overlap: {overlap(shell, plate):.1f} (posts only, should be ~0)")
    print(f"  pad/shell overlap: {overlap(pad, shell):.1f} ; lid/shell: {overlap(lid, shell):.1f}")
    bb = shell.BoundingBox()
    print(f"  shell bbox x {bb.xmin:.0f}..{bb.xmax:.0f}  y {bb.ymin:.0f}..{bb.ymax:.0f}  z {bb.zmin:.0f}..{bb.zmax:.0f}")
    print(f"  food hopper cavity ~{vol(cav.cut(wedge).intersect(inner_clear)) / 1000:.1f} mL")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    run_checks()
    for k, s in PRINTED.items():
        cq.exporters.export(cq.Workplane(obj=s), f"{OUT}/{k}.step")
        cq.exporters.export(cq.Workplane(obj=s), f"{OUT}/{k}.stl", tolerance=0.05, angularTolerance=0.1)
    asm = cq.Assembly(name="rat_car")
    palette = {"plate": (0.35, 0.35, 0.4), "shell": (0.75, 0.6, 0.5), "nape_pad": (0.9, 0.3, 0.3),
               "nape_tower": (0.4, 0.4, 0.8), "refill_lid": (0.8, 0.7, 0.55),
               "hopper": (0.9, 0.8, 0.2), "gate_flap": (0.2, 0.7, 0.3)}
    for k, s in PRINTED.items():
        asm.add(cq.Workplane(obj=s), name=k, color=cq.Color(*palette[k]))
    for k, s in REF.items():
        asm.add(cq.Workplane(obj=s), name="ref_" + k, color=cq.Color(0.15, 0.55, 0.25, 0.8))
    asm.save(f"{OUT}/rat_car_assembly.step")
    for k, s in REF.items():
        cq.exporters.export(cq.Workplane(obj=s), f"{OUT}/ref_{k}.stl", tolerance=0.1)
    print("written to", OUT)
