# Rat car CAD (parametric starter, CadQuery)

Units mm; X forward, Y left, Z up. `python rat_car_cad.py out` regenerates everything
(about 40 s). Edit the PARAMETERS block at the top of `rat_car_cad.py`, then re-run.
Needs: `pip install cadquery trimesh matplotlib` (the last two only for `render.py`).

## Printed parts (STL + STEP in `out/`)
| Part | Notes |
|---|---|
| plate | Chassis plate, same footprint as the shell. Wheel notches, N20 motor cradles underneath, Pi standoffs, camera post, caster and shell screw holes, battery strap slots |
| shell | 2.4 mm hollow dome with six screw posts, wheel-free walls, nape hole, refill hole, camera window, two sonar holes, rear food exit |
| nape_pad | Flush plug that sits about 2 mm proud, retained by lips under the shell. Needs a soft spring or foam so it rests 1 mm above the switch |
| nape_tower | Switch pedestal on the plate, pocket for a 12 mm tact switch |
| hopper | Food insert, about 32 mL, 20 degree sloped floor, rear exit slot, servo landing pad |
| gate_flap | Flap hinged at the top of the exit, swings 90 degrees to the rear without hitting anything (checked) |
| refill_lid | Cut from the shell, so it matches the curve. Friction fit, no latch yet |

Print the shell upside down (open side up) if you can: no supports for the dome interior,
except the screw posts. Use PETG or similar and 3 or more perimeters. Orient the plate flat.

## Assumed parts (green dummies, written as `ref_*.stl` when you run the script; check these against your parts)
Pi 4 or 5 (85x56, 58x49 holes), 2 N20 gearmotors (12x10x24) with 43x12 mm wheels,
HC-SR04 (45x20x15), Pi camera module (25x24x11.5, 21x12.5 holes), 12 mm tact switch,
SG90 servo lying on its side, TB6612 driver (20x20x4), 77x40x20 battery pack under the
plate, front ball caster (12 mm ball). Not modeled: wiring, screws, horn, tail, ears.

## Fit check (run automatically)
No interferences between any part and any dummy at the current dimensions.

## Known gaps / things to verify with real parts
- Servo horn, flap mounting and gate throw were only checked in CAD. Test with the servo
  before putting a cat near it.
- The sonar board top edge slightly blocks the bottom of the camera view. Move the camera
  up a bit or use a smaller distance sensor.
- Hopper slope and exit size (17 x 12 mm) assume kibble about 8-10 mm. Treats may jam.
- Nape pad return spring, pad flange retention and lid latch are only roughed in.
- Add a physical power switch and enclose all wiring. Round every outer edge before printing
  if your cat will chew it.
