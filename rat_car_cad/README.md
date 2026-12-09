# Rat car CAD v2 (parametric, CadQuery)

Units mm; X forward, Y left, Z up. `python rat_car_cad.py out` regenerates everything
(about 2 min), `python render.py out` makes the preview images.
Needs: `pip install cadquery trimesh matplotlib`. Edit the PARAMETERS block at the top
of `rat_car_cad.py` when you have real parts.

## Printed parts (STL + STEP in `out/`)
| Part | Notes |
|---|---|
| plate | Chassis plate with wheel notches, motor cradles, Pi standoffs, camera post, screw holes, and the food-tray base (ramp, bearing post, servo bracket wall) |
| shell | Body dome, open at the front, 4 screw posts, nape hole, refill hole, rear food exit |
| head | Separate piece: snout, round ears, nose bump, two sonar "eyes", forehead camera window, 2 screw posts, 5.8 mm sleeve that slides inside the body |
| tray | Food tray, pivots on the servo shaft at the back. Tilts 60 degrees and pours out the rear |
| refill_lid | Cut from the shell so it matches the curve. Friction fit, no latch |
| nape_pad / nape_tower | Same as v1: pad plus switch pedestal |

`tray_poured_pose.stl` is for viewing only (the tray tilted 60 degrees).

## How the food pourer works
1. Before a game, take off the lid and put a small portion in the tray (about 4 mL, roughly
   5-8 pieces of kibble; the rear lip is 4 mm high so it stays put while driving).
2. At the end of a game, the servo turns the tray 60 degrees (front end up). Kibble slides
   back over the lip, down a short ramp and out of the slot in the rear wall.
3. The servo returns to 0 degrees. The tray is not a hopper and has no gate, so nothing
   can jam, and each game can pour only what you loaded.
Servo angles: closed = 0 degrees, pour = 60 degrees (change TILT_DEG, and the servo
angles in `config.py` of the control code).

## Assumed parts (green dummies; `ref_*.stl` are written when you run the script)
Pi 4 or 5 footprint (85x56), 2 small gearmotors (12x10x24) with 43x12 mm wheels, HC-SR04
as the face, Pi camera module, 12 mm tact switch, SG90 (single-arm horn), TB6612 driver,
77x40x20 battery under the plate, 12 mm ball caster. Your 12V "cheapest" motors are
probably bigger: tell me their size and I will resize the cradles and wheel notches.
Side sonars are NOT modeled yet.

## Fit check (run automatically)
Zero interferences between printed parts and dummies. The tray was swept from 0 to 70
degrees against the plate, shell, lid, servo and Pi: clean up to 45 degrees, under 1 mm^3
touching at 60-70 degrees (the ramp edge).

## Things to verify with real parts
- Horn: it is modeled as a 13 mm disc. Glue or screw your SG90 horn to the tray's +Y wall
  (two pilot holes and a screwdriver access hole are included).
- The servo must reach 60 degrees reliably without stalling. Check with the tray empty first.
- Kibble size matters: the exit slot is 17 mm wide and 13 mm tall.
- The ears are 3 mm thick and fused to the head. They will break if a cat bites or claws
  them hard, so thicken them (EAR_T) or leave them off. Round all edges, and remove the
  nose bump if it comes loose.
- Print the head and shell open side up. PETG or similar, 3 or more perimeters.
- The camera lens window sits above the sonar eyes, and the sonar board top edge still
  blocks a little of the camera's lower view.
