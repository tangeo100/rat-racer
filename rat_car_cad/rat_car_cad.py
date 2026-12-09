"""Parametric CAD for the rat car (CadQuery). Units: mm. X forward, Y left, Z up.

v2: separate head (ears, nose, sonar "eyes"), and a servo-tilted food tray that
pours one portion out of the back. Run:  python rat_car_cad.py [outdir]
Edit the PARAMETERS block when you have real parts.
"""
import math, os, sys
import cadquery as cq

V = cq.Vector
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"

# ----------------------------- PARAMETERS ---------------------------------
WALL = 2.4
Z0 = 29.5                       # top of chassis plate (shell starts here)
PLATE_T = 3.0
N_SUPER = 2.5
STATIONS = [(-100, 30, 26), (-92, 44, 38), (-70, 52, 50), (-40, 52, 58),
            (0, 52, 58), (30, 48, 56), (50, 40, 50), (66, 38, 47),
            (82, 38, 42), (98, 36, 36), (112, 34, 32)]

# Drive: N20-size gearmotors (placeholder: replace with your motor's size)
WHEEL_D, WHEEL_W, WHEEL_Y, AXLE_X = 43.0, 12.0, 37.0, -15.0
MOTOR_W, MOTOR_H, MOTOR_LEN, MOTOR_Y0 = 12.0, 10.0, 24.0, 3.0
PI = dict(size=(85, 56, 17), x=-12.0, standoff=6.0)
PI_HOLES = [(-39, -24.5), (-39, 24.5), (19, -24.5), (19, 24.5)]
DRIVER = dict(size=(20, 20, 4), x=41.0)
BATT = dict(size=(77, 40, 20), x0=14.0, z0=6.0)
CASTER_X, CASTER_R = 98.0, 6.0
SONAR = dict(size=(15, 45, 20), x=101.0, zc=10.5)
CAM = dict(size=(11.5, 25, 24), x0=74.0, zc=24.0)
NAPE_X, SW = 60.0, (12.0, 12.0, 7.3)
NAPE_HOLE = (28.0, 24.0)
PAD_CLEAR = 0.4

# Head (separate print, plugs into the body with a sleeve and 2 screws)
X_SPLIT = 80.0
SPIGOT_LEN, SPIGOT_T, SPIGOT_CLEAR = 5.8, 1.6, 0.5
EAR_R, EAR_T, EAR_Y, EAR_X, EAR_ZREL = 12.5, 3.0, 27.0, 93.5, 37.0
NOSE_R = 3.6

# Food tray: pivots on the servo shaft at the back, pours rearwards
X_P, Z_P = -86.0, Z0 + 9.0       # pivot (servo shaft axis along Y)
TRAY_L, TRAY_HW, TRAY_WALL = 28.0, 8.4, 1.6
TRAY_FLOOR_TOP = -2.0            # relative to Z_P; floor is 2 mm thick
TRAY_H, LIP_H, LIP_T = 10.0, 4.0, 1.5
TILT_DEG = 60.0                  # pour angle (front end rises)
SERVO = dict(body=(22.5, 22.7, 12.2), shaft_from_end=5.5)
SV_WALL_Y0, SV_WALL_Y1 = 14.9, 18.8      # servo bracket wall
SV_TOP_Y = 14.8                           # case top face (boss points to -y)
HORN_Y0, HORN_Y1 = TRAY_HW + TRAY_WALL, 12.3
EXIT_W = 17.0
LID_BOX = (-83.0, -61.0, 10.0)            # x0, x1, half-width
LID_CLEAR = 0.35
# ----------------------------------------------------------------------------

def sp(v, p):
    return math.copysign(abs(v) ** p, v)

def section(x, w, h, n=48):
    pts = [V(x, w * sp(math.cos(2 * math.pi * i / n), 2 / N_SUPER),
             Z0 + h * sp(math.sin(2 * math.pi * i / n), 2 / N_SUPER)) for i in range(n)]
    return cq.Wire.assembleEdges([cq.Edge.makeSpline(pts, periodic=True)])

def loft(shrink=0.0):
    last = len(STATIONS) - 1
    st = []
    for i, (x, w, h) in enumerate(STATIONS):
        xx = x + shrink if i == 0 else x - shrink if i == last else x
        st.append(section(xx, w - shrink, h - shrink))
    return cq.Solid.makeLoft(st, False)

def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

def cyl(r, h, x, y, z, d):
    return cq.Solid.makeCylinder(r, h, V(x, y, z), V(*d))

def width_at(x):
    for (xa, wa, ha), (xb, wb, hb) in zip(STATIONS, STATIONS[1:]):
        if xa <= x <= xb:
            t = (x - xa) / (xb - xa)
            return wa + t * (wb - wa), ha + t * (hb - ha)
    raise ValueError(x)

outer, inner = loft(0), loft(WALL)
ZP0 = Z0 - PLATE_T
SLAB = box(-200, 200, -100, 100, Z0, Z0 + 200)

# ------------------------------ plate -------------------------------------
plate = outer.intersect(box(-200, 200, -100, 100, ZP0, Z0))
for sgn in (1, -1):
    y0, y1 = (29, 100) if sgn > 0 else (-100, -29)
    plate = plate.cut(box(AXLE_X - 26, AXLE_X + 26, y0, y1, ZP0 - 1, Z0 + 1))
    ya, yb = (4, 26) if sgn > 0 else (-26, -4)
    cradle = box(AXLE_X - 8.1, AXLE_X + 8.1, ya, yb, 12.0, ZP0)
    pocket = box(AXLE_X - MOTOR_W / 2 - 0.15, AXLE_X + MOTOR_W / 2 + 0.15,
                 ya - 1, yb + 1, 21.5 - MOTOR_H / 2 - 0.15, ZP0)
    plate = plate.fuse(cradle).cut(pocket)
    for dx in (-6.5, 6.5):
        plate = plate.cut(cyl(1.1, 8, AXLE_X + dx, (ya + yb) / 2, 13, (0, 0, 1)))
for dx, dy in PI_HOLES:
    x, y = PI["x"] + dx, dy
    plate = plate.fuse(cyl(2.75, PI["standoff"], x, y, Z0, (0, 0, 1)))
    plate = plate.cut(cyl(1.1, PI["standoff"] + 1, x, y, Z0 + 0.5, (0, 0, 1)))
CAM_ZC = Z0 + CAM["zc"]
post = box(71, 74, -14, 14, Z0, CAM_ZC + 14)
for dy in (-10.5, 10.5):
    for dz in (-6.25, 6.25):
        post = post.cut(cyl(1.0, 4, 70.5, dy, CAM_ZC + dz, (1, 0, 0)))
plate = plate.fuse(post)

# body + head screw posts: (x, sign)
SCREWS_BODY = [(-65, 1), (-65, -1), (30, 1), (30, -1), (60, 1), (60, -1)]
SCREWS_HEAD = [(88, 1), (88, -1)]
def make_posts(lst):
    out = None
    for x, s in lst:
        w, _ = width_at(x)
        y = s * (w - WALL - 4.0)
        p = cyl(3.5, 12, x, y, Z0, (0, 0, 1)).fuse(
            box(x - 2, x + 2, min(y, s * w), max(y, s * w), Z0, Z0 + 12))
        p = p.cut(cyl(1.1, 10, x, y, Z0 + 1, (0, 0, 1)))
        out = p if out is None else out.fuse(p)
    return out.intersect(outer)
for x, s in SCREWS_BODY + SCREWS_HEAD:
    w, _ = width_at(x)
    plate = plate.cut(cyl(1.4, 6, x, s * (w - WALL - 4.0), ZP0 - 1, (0, 0, 1)))
for x in (25, 80):
    for s in (-1, 1):
        plate = plate.cut(box(x - 5, x + 5, s * 23 - 1.5, s * 23 + 1.5, ZP0 - 1, Z0 + 1))
for dy in (-12, 12):
    plate = plate.cut(cyl(1.6, 6, CASTER_X, dy, ZP0 - 1, (0, 0, 1)))

# ---- dispenser base (printed with the plate): ramp, bearing post, servo wall
XR0 = -97.6
ramp = (cq.Workplane("XZ").polyline([(XR0, Z0), (XR0, Z0 + 2.6), (X_P - 1.5, Z0 + 7.2),
                                     (X_P - 1.5, Z0)]).close()
        .extrude(-2 * 9.6).translate(V(0, -9.6, 0)).val())
plate = plate.fuse(ramp)
for s in (1, -1):
    plate = plate.fuse(box(XR0, -93.2, s * 9.6 if s > 0 else -11.2,
                           11.2 if s > 0 else -9.6, Z0, Z0 + 16))
plate = plate.fuse(box(X_P - 5, X_P + 5, -16.2, -10.6, Z0, Z_P + 5)
                   .cut(cyl(1.7, 8, X_P, -17, Z_P, (0, 1, 0))))
sv_x0 = X_P - SERVO["shaft_from_end"]
wall = box(sv_x0 - 5.5, sv_x0 + SERVO["body"][0] + 5.5, SV_WALL_Y0, SV_WALL_Y1,
           Z0, Z_P + 10)
wall = wall.cut(box(sv_x0 - 0.2, sv_x0 + SERVO["body"][0] + 0.2, SV_WALL_Y0 - 1, SV_WALL_Y1 + 1,
                    Z_P - 6.3, Z_P + 6.3))
for xx in (sv_x0 - 2.35, sv_x0 + SERVO["body"][0] + 2.35):
    wall = wall.cut(cyl(0.8, 3.5, xx, SV_WALL_Y1 - 3.0, Z_P, (0, 1, 0)))
plate = plate.fuse(wall)

# ------------------------------ body shell --------------------------------
full = outer.cut(inner).intersect(SLAB)
body = full.intersect(box(-200, X_SPLIT, -100, 100, 0, 200)).fuse(
    make_posts(SCREWS_BODY).intersect(box(-200, X_SPLIT, -100, 100, 0, 200)))
nx = NAPE_X
body = body.cut(box(nx - NAPE_HOLE[0] / 2, nx + NAPE_HOLE[0] / 2,
                    -NAPE_HOLE[1] / 2, NAPE_HOLE[1] / 2, Z0 + 20, Z0 + 100))
lx0, lx1, lhw = LID_BOX
body = body.cut(box(lx0 - LID_CLEAR, lx1 + LID_CLEAR, -lhw - LID_CLEAR, lhw + LID_CLEAR,
                    Z0 + 20, Z0 + 100))
body = body.cut(box(-102, -96, -(EXIT_W + 2) / 2, (EXIT_W + 2) / 2, Z0 + 2.4, Z0 + 16))

# ------------------------------ head --------------------------------------
head = full.intersect(box(X_SPLIT, 200, -100, 100, 0, 200))
sleeve = loft(WALL + SPIGOT_CLEAR).cut(loft(WALL + SPIGOT_CLEAR + SPIGOT_T)) \
    .intersect(box(X_SPLIT - SPIGOT_LEN, X_SPLIT + 0.05, -100, 100, Z0, Z0 + 200))
head = head.fuse(sleeve)
head = head.fuse(make_posts(SCREWS_HEAD))
for s in (1, -1):  # ears: round discs, leaning outward and facing forward
    d = (0.75, s * 0.66, 0.0)
    ear = cyl(EAR_R, EAR_T, EAR_X - 0.75 * EAR_T / 2, s * EAR_Y - s * 0.66 * EAR_T / 2,
              Z0 + EAR_ZREL, d)
    ear = ear.rotate(V(EAR_X, s * EAR_Y, Z0 + 30), V(EAR_X + 1, s * EAR_Y, Z0 + 30), -s * 14)
    head = head.fuse(ear)
head = head.fuse(cq.Solid.makeSphere(NOSE_R, V(113.2, 0, Z0 + SONAR["zc"]), V(0, 0, 1)))
# eyes (sonar transducers) and forehead camera window
for s in (-1, 1):
    head = head.cut(cyl(8.3, 20, 100, s * 13.0, Z0 + SONAR["zc"], (1, 0, 0)))
head = head.cut(cyl(6.5, 40, CAM["x0"] + CAM["size"][0], 0, CAM_ZC, (1, 0, 0)))
for s in (-1, 1):  # screw clearance on the head posts is the post pilot hole itself
    pass

# ------------------------------ nape pad / tower / lid --------------------
hx0, hx1 = nx - NAPE_HOLE[0] / 2 + PAD_CLEAR, nx + NAPE_HOLE[0] / 2 - PAD_CLEAR
hy = NAPE_HOLE[1] / 2 - PAD_CLEAR
plug_box = box(hx0, hx1, -hy, hy, Z0 + 20, Z0 + 100)
pad = outer.translate(V(0, 0, 2.0)).intersect(plug_box).cut(inner.translate(V(0, 0, -0.6)))
SW_TOP = Z0 + 36.0 - 1.0
FL_Z0, FL_Z1 = Z0 + 36.0, Z0 + 37.6
pad = pad.fuse(box(nx - 11, nx + 11, -14, 14, FL_Z0, FL_Z1))
pad = pad.fuse(box(nx - 10.5, nx + 10.5, -hy + 2, hy - 2, FL_Z1 - 0.1, Z0 + 44.0))
tower = box(nx - 9, nx + 9, -9, 9, Z0, SW_TOP - SW[2])
tower = tower.cut(box(nx - SW[0] / 2 - 0.2, nx + SW[0] / 2 + 0.2, -SW[1] / 2 - 0.2,
                      SW[1] / 2 + 0.2, SW_TOP - SW[2] - 3, SW_TOP - SW[2] + 1))
tower = tower.cut(box(nx - 3, nx + 3, -12, 12, SW_TOP - SW[2] - 3, SW_TOP - SW[2] - 0.5))
lid = outer.cut(inner).intersect(box(lx0, lx1, -lhw, lhw, Z0 + 20, Z0 + 100))

# ------------------------------ food tray ---------------------------------
OW = TRAY_HW + TRAY_WALL
FT = Z_P + TRAY_FLOOR_TOP
tray = box(X_P - LIP_T, X_P + TRAY_L, -OW, OW, FT - 2, FT)
for s in (1, -1):
    tray = tray.fuse(box(X_P - LIP_T, X_P + TRAY_L, TRAY_HW if s > 0 else -OW,
                         OW if s > 0 else -TRAY_HW, FT - 2, FT + TRAY_H))
tray = tray.fuse(box(X_P + TRAY_L - TRAY_WALL, X_P + TRAY_L, -OW, OW, FT - 2, FT + TRAY_H))
tray = tray.fuse(box(X_P - LIP_T, X_P, -TRAY_HW, TRAY_HW, FT, FT + LIP_H))
tray = tray.fuse(cyl(1.45, 4.6, X_P, -OW, Z_P, (0, -1, 0)))             # axle stub (-y)
tray = tray.cut(cyl(3.0, 3.0, X_P, TRAY_HW - 0.1, Z_P, (0, 1, 0)))     # horn screw access (+y)
for dx in (-7.5, 7.5):
    tray = tray.cut(cyl(0.8, 3.0, X_P + dx, TRAY_HW - 0.1, Z_P, (0, 1, 0)))  # horn pilot holes
tray_vol_ml = (TRAY_L - TRAY_WALL + 0) * 2 * TRAY_HW * TRAY_H / 1000.0

def tray_at(deg):
    """Tray tilted so its front end rises."""
    return tray.rotate(V(X_P, 0, Z_P), V(X_P, 1, Z_P), -deg)

PRINTED = dict(plate=plate, shell=body, head=head, nape_pad=pad, nape_tower=tower,
               refill_lid=lid, tray=tray)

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
REF["camera"] = box(CAM["x0"], CAM["x0"] + CAM["size"][0], -12.5, 12.5, CAM_ZC - 12, CAM_ZC + 12)
REF["nape_switch"] = box(nx - 6, nx + 6, -6, 6, SW_TOP - SW[2], SW_TOP)
REF["servo"] = box(sv_x0, sv_x0 + SERVO["body"][0], SV_TOP_Y, SV_TOP_Y + SERVO["body"][1],
                   Z_P - 6.1, Z_P + 6.1)
REF["horn"] = cyl(6.5, HORN_Y1 - HORN_Y0, X_P, HORN_Y0, Z_P, (0, 1, 0))
for s in (1, -1):
    y0, y1 = (MOTOR_Y0, MOTOR_Y0 + MOTOR_LEN) if s > 0 else (-(MOTOR_Y0 + MOTOR_LEN), -MOTOR_Y0)
    nm = 'L' if s > 0 else 'R'
    REF[f"motor_{nm}"] = box(AXLE_X - MOTOR_W / 2, AXLE_X + MOTOR_W / 2, y0, y1,
                            21.5 - MOTOR_H / 2, 21.5 + MOTOR_H / 2)
    REF[f"wheel_{nm}"] = cyl(WHEEL_D / 2, WHEEL_W, AXLE_X, s * WHEEL_Y - WHEEL_W / 2, 21.5, (0, 1, 0))

# ------------------------------ checks ------------------------------------
def overlap(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:
        return float("nan")

def run_checks():
    print("== validity / volume (mm^3)")
    for k, s in {**PRINTED, **REF}.items():
        print(f"  {k:12s} valid={s.isValid()} vol={s.Volume():10.0f}")
    parts = {**PRINTED, **REF}
    allowed = {("plate", "shell"), ("shell", "refill_lid"), ("shell", "nape_pad"),
               ("shell", "head")}
    names = list(parts); bad = 0
    print("== interferences (> 1 mm^3)")
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (a, b) in allowed or (b, a) in allowed or (a in REF and b in REF):
                continue
            o = overlap(parts[a], parts[b])
            if o != o or o > 1.0:
                print(f"  {a} x {b}: {o:.1f}"); bad += 1
    print(f"  total flagged: {bad}")
    print("== extras")
    print(f"  shell vs head sleeve overlap: {overlap(body, head):.1f} (want ~0)")
    print(f"  shell vs plate overlap: {overlap(body, plate):.1f}")
    print(f"  tray capacity ~{tray_vol_ml:.1f} mL (inner box, before the rear lip)")
    print("== tray tilt sweep (overlap mm^3 with plate / shell / lid / servo / horn-free)")
    worst = 0
    for deg in (0, 15, 30, 45, TILT_DEG, TILT_DEG + 10):
        t = tray_at(deg)
        bb = t.BoundingBox()
        r = [overlap(t, plate), overlap(t, body), overlap(t, lid), overlap(t, REF["servo"]),
             overlap(t, REF["pi"])]
        worst = max(worst, max(r[:3] + r[3:]))
        print(f"  {deg:5.0f} deg  plate {r[0]:.1f} shell {r[1]:.1f} lid {r[2]:.1f} "
              f"servo {r[3]:.1f} pi {r[4]:.1f}  front z_rel {bb.zmax - Z0:.1f}")
    return worst

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    run_checks()
    for k, s in PRINTED.items():
        cq.exporters.export(cq.Workplane(obj=s), f"{OUT}/{k}.step")
        cq.exporters.export(cq.Workplane(obj=s), f"{OUT}/{k}.stl", tolerance=0.05, angularTolerance=0.1)
    asm = cq.Assembly(name="rat_car")
    pal = {"plate": (0.35, 0.35, 0.4), "shell": (0.75, 0.6, 0.5), "head": (0.82, 0.68, 0.55),
           "nape_pad": (0.9, 0.3, 0.3), "nape_tower": (0.4, 0.4, 0.8),
           "refill_lid": (0.8, 0.7, 0.55), "tray": (0.9, 0.8, 0.2)}
    for k, s in PRINTED.items():
        asm.add(cq.Workplane(obj=s), name=k, color=cq.Color(*pal[k]))
    asm.add(cq.Workplane(obj=tray_at(TILT_DEG)), name="tray_poured_pose",
            color=cq.Color(0.9, 0.8, 0.2, 0.5))
    for k, s in REF.items():
        asm.add(cq.Workplane(obj=s), name="ref_" + k, color=cq.Color(0.15, 0.55, 0.25, 0.8))
    asm.save(f"{OUT}/rat_car_assembly.step")
    cq.exporters.export(cq.Workplane(obj=tray_at(TILT_DEG)), f"{OUT}/tray_poured_pose.stl", tolerance=0.1)
    for k, s in REF.items():
        cq.exporters.export(cq.Workplane(obj=s), f"{OUT}/ref_{k}.stl", tolerance=0.1)
    print("written to", OUT)
