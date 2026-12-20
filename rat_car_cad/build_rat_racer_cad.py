"""
Rat Racer — Parametric 3D-Printable CAD Generator (CadQuery -> STEP & STL)
Architecture:
  1. rat_chassis.step / .stl   : Flat-printing base pan with stepped rabbet seal,
                                 Pi 5 standoffs, 2-wheel differential mounts,
                                 front/rear skid pocket, and bottom battery hatch cutout.
  2. rat_battery_hatch.step/.stl: Flush bottom battery door with gasket lip & screw bosses.
  3. rat_shell.step / .stl     : Lofted RC-mouse upper shell with nose camera bezel,
                                 tangent-flat HC-SR04 sensor pockets, nape switch recess,
                                 and sealed rear bulkhead with slide-back Kong dock rail.
  4. rat_kong_pod.step / .stl  : Detachable straight-back slide Kong-style puzzle pod
                                 with blind SG90 locking-pin notch & internal baffle ribs.

Print Notes (FDM, 0.2 mm layer height, PETG recommended):
  - All parts are oriented Z-up for minimal/no supports.
  - Default clearances: 0.4 mm slip fit on sliding rails, rabbet seam, and sensor pockets.
  - Minimum wall thickness: 3.0 mm (structural) / 2.4 mm (baffles).
  - Run locally with:  pip install cadquery && python build_rat_racer_cad.py
"""

import cadquery as cq

# ==============================================================================
# 1. GLOBAL PARAMETERS (mm)
# ==============================================================================
L = 255.0               # Overall nose-to-tail length
W = 135.0               # Overall width at crown
H = 98.0                # Overall crown height
WALL = 3.0              # Structural shell & chassis wall thickness
CLEAR = 0.4             # FDM slip-fit tolerance

# Hardware dimensions (from README.md / standard footprints)
PI_BOARD = (85.0, 56.0) # Raspberry Pi 5 PCB
PI_HOLES = (58.0, 49.0) # M2.5 mounting hole pattern (centered in board)
WHEELBASE = 120.0       # Matches WHEELBASE = 0.12 m in config.py
SONAR_PCB = (45.0, 20.0)# HC-SR04 board cutout (optional relief)
SONAR_CAN_D = 16.4      # HC-SR04 transducer cylinder OD + slip fit
SONAR_CAN_PITCH = 26.0  # Center-to-center distance between emitter & receiver

# Camera nose bezel (standard Pi Camera v3 / wide-angle module ~25x24 mm)
CAM_W, CAM_H = 25.5, 24.5
CAM_LENS_D = 14.0

# Stepped rabbet seal & gasket
RABBET_W = 3.5
RABBET_H = 5.0

# Bottom battery hatch (forward-center belly bay for 7.4V LiPo/NiMH pack)
BAT_L, BAT_W = 78.0, 42.0
BAT_X = 72.0            # Center X of battery hatch

# Rear straight-back slide Kong pod & SG90 locking pin
DOCK_W = 46.0           # Rail width at tail bulkhead
DOCK_H = 30.0           # Rail height at tail bulkhead
DOCK_DEPTH = 28.0       # Slide-in engagement depth
PIN_D = 4.2             # SG90-actuated locking pin bore (4 mm pin + slip fit)

# ==============================================================================
# 2. BASE CHASSIS PAN (prints flat on Z = 0)
# ==============================================================================
def build_chassis():
    # Outer flat bottom pan
    base = (
        cq.Workplane("XY")
        .box(L - 16.0, W - 12.0, WALL, centered=(True, True, False))
        .translate((L / 2.0, 0.0, 0.0))
        .edges("|Z")
        .fillet(28.0)
    )

    # Perimeter stepped rabbet lip (shell drops over this with foam/TPU gasket)
    rim_outer = (
        cq.Workplane("XY")
        .workplane(offset=WALL)
        .box(L - 18.0, W - 14.0, RABBET_H, centered=(True, True, False))
        .translate((L / 2.0, 0.0, 0.0))
        .edges("|Z")
        .fillet(27.0)
    )
    rim_inner = (
        cq.Workplane("XY")
        .workplane(offset=WALL)
        .box(L - 18.0 - 2 * RABBET_W, W - 14.0 - 2 * RABBET_W, RABBET_H + 1.0,
             centered=(True, True, False))
        .translate((L / 2.0, 0.0, 0.0))
        .edges("|Z")
        .fillet(24.0)
    )
    chassis = base.union(rim_outer.cut(rim_inner))

    # Raspberry Pi 5 standoffs (M2.5 bosses with 2.2 mm pilot holes for inserts/tapping)
    pi_cx, pi_cy = 132.0, 0.0
    for dx in (-PI_HOLES[0] / 2.0, PI_HOLES[0] / 2.0):
        for dy in (-PI_HOLES[1] / 2.0, PI_HOLES[1] / 2.0):
            boss = (
                cq.Workplane("XY")
                .workplane(offset=WALL)
                .center(pi_cx + dx, pi_cy + dy)
                .circle(4.2)
                .extrude(6.0)
                .faces(">Z")
                .hole(2.2)
            )
            chassis = chassis.union(boss)

    # 2-Wheel Differential Drive Motor Slots (left/right at WHEELBASE = 120 mm)
    for side in (-1, 1):
        slot = (
            cq.Workplane("XY")
            .workplane(offset=-1.0)
            .center(115.0, side * (WHEELBASE / 2.0 - 4.0))
            .box(38.0, 14.0, WALL + 3.0, centered=(True, True, False))
        )
        chassis = chassis.cut(slot)

    # Bottom battery hatch cutout + recessed perimeter gasket ledge
    bat_cut = (
        cq.Workplane("XY")
        .workplane(offset=-1.0)
        .center(BAT_X, 0.0)
        .box(BAT_L, BAT_W, WALL + 2.0, centered=(True, True, False))
    )
    chassis = chassis.cut(bat_cut)

    # Two captive M3 thumb-screw bosses flanking the battery bay
    for side in (-1, 1):
        tab = (
            cq.Workplane("XY")
            .workplane(offset=WALL)
            .center(BAT_X + side * (BAT_L / 2.0 + 7.0), 0.0)
            .circle(5.5)
            .extrude(4.0)
            .faces(">Z")
            .hole(3.2)
        )
        chassis = chassis.union(tab)

    return chassis


# ==============================================================================
# 3. BOTTOM BATTERY HATCH (prints flat on Z = 0)
# ==============================================================================
def build_battery_hatch():
    door = (
        cq.Workplane("XY")
        .box(BAT_L + 22.0, BAT_W + 10.0, 2.6, centered=(True, True, False))
        .edges("|Z")
        .fillet(4.0)
    )
    # Inner centering plug (leaves 0.4 mm slip fit + gasket lip)
    plug = (
        cq.Workplane("XY")
        .workplane(offset=2.6)
        .box(BAT_L - 2 * CLEAR, BAT_W - 2 * CLEAR, 2.2, centered=(True, True, False))
        .edges("|Z")
        .fillet(2.5)
    )
    door = door.union(plug)

    # M3 clearance holes matching chassis bosses
    for side in (-1, 1):
        hole = (
            cq.Workplane("XY")
            .workplane(offset=-1.0)
            .center(side * (BAT_L / 2.0 + 7.0), 0.0)
            .circle(1.8)
            .extrude(6.0)
        )
        door = door.cut(hole)

    return door


# ==============================================================================
# 4. MOUSE BODY SHELL (prints flat rim-down on Z = 0)
# ==============================================================================
def build_shell():
    # Lofted nose-to-tail RC mouse profile
    sections = [
        (10.0, 32.0, 26.0),    # nose / camera bezel
        (55.0, 94.0, 62.0),    # cheeks
        (125.0, 132.0, 94.0),  # widest crown
        (198.0, 108.0, 76.0),  # nape / rump shoulder
        (246.0, 56.0, 44.0),   # sealed tail bulkhead for Kong dock
    ]
    wires = [
        cq.Workplane("YZ").workplane(offset=x).ellipse(wi / 2.0, hi / 2.0).wires().val()
        for x, wi, hi in sections
    ]
    solid = cq.Solid.makeLoft(wires)
    shell = cq.CQ(solid).shell(-WALL)

    # Trim bottom flat at Z = 0 so shell sits cleanly on chassis rabbet
    cutter = (
        cq.Workplane("XY")
        .workplane(offset=-60.0)
        .box(L * 1.6, W * 1.6, 60.0, centered=(True, True, False))
    )
    shell = shell.cut(cutter)

    # Front Camera Nose Aperture (centered at Z = 22 mm)
    cam_hole = (
        cq.Workplane("YZ")
        .workplane(offset=0.0)
        .center(0.0, 22.0)
        .circle(CAM_LENS_D / 2.0)
        .extrude(30.0)
    )
    shell = shell.cut(cam_hole)

    # Flush-Mount HC-SR04 Ultrasonic Pockets (front lower + two angled sides)
    for y_off in (-SONAR_CAN_PITCH / 2.0, SONAR_CAN_PITCH / 2.0):
        front_can = (
            cq.Workplane("YZ")
            .workplane(offset=0.0)
            .center(y_off, 9.0)
            .circle(SONAR_CAN_D / 2.0)
            .extrude(36.0)
        )
        shell = shell.cut(front_can)

    for side in (-1, 1):
        for dx in (-SONAR_CAN_PITCH / 2.0, SONAR_CAN_PITCH / 2.0):
            side_can = (
                cq.Workplane("XZ")
                .workplane(offset=side * (W / 2.0 - 2.0))
                .center(96.0 + dx, 24.0)
                .circle(SONAR_CAN_D / 2.0)
                .extrude(side * -30.0)
            )
            shell = shell.cut(side_can)

    # Dorsal Nape Sensor Recess (forward of tail dock, triggers detach)
    nape_cut = (
        cq.Workplane("XY")
        .workplane(offset=20.0)
        .center(178.0, 0.0)
        .box(34.0, 26.0, H)
    )
    shell = shell.cut(nape_cut)

    # Rear Sealed Bulkhead + Straight-Back Slide Dock Housing
    dock_housing = (
        cq.Workplane("XY")
        .workplane(offset=WALL)
        .center(234.0, 0.0)
        .box(DOCK_DEPTH + 8.0, DOCK_W + 10.0, DOCK_H + 8.0, centered=(True, True, False))
        .edges("|Z")
        .fillet(4.0)
    )
    dock_slot = (
        cq.Workplane("XY")
        .workplane(offset=WALL + 3.0)
        .center(234.0 + 4.0, 0.0)
        .box(DOCK_DEPTH + 4.0, DOCK_W + 2 * CLEAR, DOCK_H + 2 * CLEAR,
             centered=(True, True, False))
    )
    # Cross-hole for SG90 side-sliding locking pin
    pin_hole = (
        cq.Workplane("XZ")
        .workplane(offset=0.0)
        .center(230.0, WALL + 3.0 + DOCK_H / 2.0)
        .circle(PIN_D / 2.0)
        .extrude(DOCK_W / 2.0 + 14.0, both=True)
    )
    shell = shell.union(dock_housing.cut(dock_slot)).cut(pin_hole)

    return shell


# ==============================================================================
# 5. DETACHABLE KONG-STYLE PUZZLE POD (slides straight back off the tail)
# ==============================================================================
def build_kong_pod():
    # Slide-in dovetail/rectangular tongue mating with the rear dock
    tongue = (
        cq.Workplane("XY")
        .workplane(offset=0.0)
        .center(-DOCK_DEPTH / 2.0, 0.0)
        .box(DOCK_DEPTH, DOCK_W - 2 * CLEAR, DOCK_H - 2 * CLEAR,
             centered=(True, True, False))
        .edges("|Z")
        .fillet(2.5)
    )
    # Blind locking-pin notch (SG90 pin retracts to release straight back)
    notch = (
        cq.Workplane("XZ")
        .workplane(offset=0.0)
        .center(-DOCK_DEPTH / 2.0 - 4.0, DOCK_H / 2.0)
        .circle(PIN_D / 2.0 + 0.3)
        .extrude(DOCK_W / 2.0 + 2.0, both=True)
    )
    tongue = tongue.cut(notch)

    # Rounded Kong-like outer puzzle body
    body = (
        cq.Workplane("XY")
        .workplane(offset=0.0)
        .center(22.0, 0.0)
        .box(44.0, 48.0, 44.0, centered=(True, True, False))
        .edges()
        .fillet(12.0)
    )
    cavity = (
        cq.Workplane("XY")
        .workplane(offset=4.0)
        .center(22.0, 0.0)
        .box(34.0, 38.0, 36.0, centered=(True, True, False))
        .edges()
        .fillet(8.0)
    )
    # Narrow rear treat-dispensing aperture (add optional TPU baffle insert)
    dispense_hole = (
        cq.Workplane("YZ")
        .workplane(offset=36.0)
        .center(0.0, 22.0)
        .circle(8.5)
        .extrude(14.0)
    )
    pod = body.cut(cavity).cut(dispense_hole).union(tongue)

    # Internal baffle rib to slow down treat release when rolled
    baffle = (
        cq.Workplane("XY")
        .workplane(offset=4.0)
        .center(22.0, 6.0)
        .box(2.4, 24.0, 18.0, centered=(True, True, False))
    )
    pod = pod.union(baffle)

    return pod


# ==============================================================================
# 6. EXPORT STEP & STL FILES
# ==============================================================================
if __name__ == "__main__":
    parts = {
        "rat_chassis": build_chassis(),
        "rat_battery_hatch": build_battery_hatch(),
        "rat_shell": build_shell(),
        "rat_kong_pod": build_kong_pod(),
    }
    for name, solid in parts.items():
        cq.exporters.export(solid, f"{name}.step")
        cq.exporters.export(solid, f"{name}.stl")
        print(f"Exported {name}.step and {name}.stl")
