# Rat Racer - Self-Driving Cat Catcher 🐭

A small autonomous vehicle that uses reinforcement learning to avoid being caught by cats. Built with cost-conscious, safety-first design principles and a simplified, 3D-printable RC-mouse enclosure.

## 📚 Documentation Location

All training documentation and workflow files are stored in:
```
/Desktop/Agents/Coding/.opencode/state/plans/rat-racer-training-guide.md
```

This keeps working repos clean while providing a central location for agent workflow outputs. The rat-racer repo README (this file) contains quick-reference training instructions and the current mechanical/CAD design spec.

## What You're Building

A 3D-printable RC-mouse robot car equipped with:
- **2-wheel differential drive** + low-friction rear skid/caster (no steering linkage or front wheels)
- **Front camera "nose"** for cat detection
- **3 flush-mounted ultrasonic distance sensors** for spatial awareness (front + 2 sides)
- **Nape pressure sensor(s)** for ON/OFF toggle and catch confirmation
- **Detachable Kong-style puzzle pod** held in a sealed rear tail dock by a servo-actuated locking pin; on catch, the pin retracts so the pod slides straight back for the cat to puzzle over
- **Stepped rabbet + foam/TPU gasket seal** between the upper mouse shell and base chassis pan
- **Bottom battery hatch** for quick 7.4V pack swaps without unsealing the main shell
- **RL agent (SAC policy)** that learns when to chase, flee from walls, and position optimally

Mission: Train the car to behave like a rat with good spatial awareness - detect obstacles in all directions, approach cats cautiously, and avoid crashing into walls.

---

## 3D-Printable Mechanical / CAD Design

Generate all 4 parts in both **STEP** and **STL** formats using `build_rat_racer_cad.py`:

```bash
pip install cadquery
python build_rat_racer_cad.py
```

| Part File | Role | Key Features |
|-----------|------|--------------|
| `rat_chassis.step / .stl` | Base chassis pan | Prints flat on Z=0; stepped rabbet perimeter lip, Raspberry Pi 5 M2.5 standoffs, 2-wheel drive slots (`WHEELBASE = 120 mm`), bottom battery hatch cutout, M3 thumb-screw bosses |
| `rat_battery_hatch.step / .stl` | Bottom battery door | Flush belly access for 7.4V pack swaps with inner centering plug and M3 clearance holes |
| `rat_shell.step / .stl` | RC-mouse upper shell | Lofted mouse dome trimmed flat at Z=0; nose camera aperture, flush HC-SR04 transducer pockets (front + 2 sides), dorsal nape sensor recess, sealed rear bulkhead with straight-back slide dock and `4.2 mm` SG90 locking-pin bore |
| `rat_kong_pod.step / .stl` | Detachable puzzle pod | Slides straight back off the tail dock; blind locking-pin notch, hollow treat cavity, narrow dispensing aperture, and internal baffle rib (pair with optional TPU baffle insert) |

### Print Notes (FDM, 0.4 mm nozzle)
- **Material:** PETG (or PLA+ for early fit checks); `3–4` perimeters and `20–25%` gyroid infill.
- **Layer height:** `0.2 mm` (`0.16 mm` on the Kong pod and rabbet seam for smoother sliding).
- **Clearances:** `0.4 mm` slip fit (`CLEAR`) on sliding rails, rabbet seam, and sensor pockets; `3.0 mm` structural wall thickness (`WALL`).
- **Orientation:** Print `rat_chassis`, `rat_battery_hatch`, and `rat_shell` flat rim-down on `Z = 0`.

---

## Hardware Budget ($50 without Pi)

This design uses ultrasonic HC-SR04 sensors because they are extremely cheap (~$3-5 each), reliable for obstacle detection, work with all materials (cats, furniture, walls), and easy to calibrate.

### Bill of Materials (BOM)

| Component | Qty | Cost Each | Total | Notes |
|-----------|-----|-----------|-------|-------|
| HC-SR04 ultrasonic sensor | 3 | $3-5 | $9-15 | Front + 2 sides (flush-mounted) |
| Voltage divider resistors (1kOhm, 10kOhm) | - | $2-3 | $2-3 | For 5V to 3.3V conversion |
| TB6612FNG or L298N motor driver | 1 | $6-8 | $6-8 | TB6612FNG preferred for compact fit |
| Compact DC gearmotors + drive wheels | 2 | $5-8 | $10-16 | 2-wheel differential drive (e.g., N20 / TT) |
| Rear ball caster or skid | 1 | $1-3 | $1-3 | Low-friction rear support |
| Battery (7.4V LiPo or NiMH pack) | 1 | $12-20 | $12-20 | Match motor voltage; swaps via bottom hatch |
| Angular servo (for Kong pod release pin) | 1 | $3-5 | $3-5 | Standard SG90 works |
| Tactile switches or FSR + comparator (nape) | 2-4 | $0.50-$8 | $1-15 | Side triggers and main catch sensor |
| Foam/TPU gasket strip + M2.5/M3 hardware | - | $3-5 | $3-5 | Seals rabbet seam & bottom battery hatch |
| Wiring, breadboard, connectors | - | - | $5-8 | Molex, JST, pins |
| 3D-printed chassis, shell & Kong pod | - | - | $5-10 | PETG / PLA+ |
| TOTAL | | | $47-87 | Varies by sourcing |

### Raspberry Pi Options

| Model | Price | When to Use |
|-------|-------|-------------|
| Pi 3B+ (used) | $25-30 | Final car deployment - enough for trained policy, lower control loop if needed |
| Pi 4 | $30-35 | Alternative mid-range |
| Pi 5 | $60-80 | Development and testing only - faster training, easier debugging |

Strategy: Use Pi5 to train and test now, then transfer trained policy to cheap Pi for final deployment.

---

## Setup Instructions

### Laptop Development Machine

Install Python dependencies: `pip install -r requirements-laptop.txt`

Run tests: `python -m pytest -q`

Train in simulator (compare with baseline): `python train_sim.py --steps 200000 --out policy`

### Raspberry Pi (Final Car or Test Rig)

Install Pi camera libraries: `sudo apt install python3-picamera2 python3-gpiozero python3-lgpio`

Create virtual environment: `python3 -m venv --system-site-packages .venv && source .venv/bin/activate`

Install dependencies: `pip install -r requirements-pi.txt`

Scripted baseline for testing: `python run_car.py`

Load trained policy and explore (collect RL data): `python run_car.py --policy policy.zip --explore`

### Transfer Between Machines

1. Copy `logs/` from Pi to laptop
2. Run `python finetune.py` on laptop (add real episodes to buffer)
3. Save updated model as `policy_real.zip`
4. Copy `policy_real.zip` back to Pi for next iteration

Important: Use matching library versions (`torch`, `stable-baselines3`, `ultralytics`) on both machines!

---

## Safety Checklist - DO NOT SKIP!

Power and Emergency:
- Physical power switch required! Software stop can fail if Pi freezes
- Motor driver standby pull-down prevents motors from running when powered
- Hardware watchdog optional but recommended - resets system on hang
- Never rely solely on software stop button

Mechanical Safety:
- Test with wheels off ground first to verify motor directions
- Power motors separately from Pi, share common ground
- Enclose wheels, wires, and battery inside the gasketed shell / bottom hatch
- Secure the SG90 release-pin linkage inside the rear bulkhead - no pinch points for cats/human fingers

Sensor Safety:
- HC-SR04 ECHO pin outputs 5V - use voltage divider before connecting to Pi (3.3V max)
- Forward-facing only with single sensor: adds approximately $2 parts, 1-minute wiring
- Side sensors increase crash risk during sharp turns - calibrate carefully at first

**Nape Sensor (ON/OFF Toggle & Pod Release)**:
- The nape is a dual-purpose switch:
  * **Side sensors**: Owner squeezes to POWER ON the car
  * **Main area sensor**: Cat bites/presses to trigger "catch", stop motors, and release the Kong pod
- When catch triggered: Motors stop -> wait (`SETTLE_S`) -> retract SG90 locking pin -> cat pulls Kong pod straight back
- Cover main sensor with chew-resistant pad (no small parts/exposed wires)
- Tune side trigger force for owner squeeze vs accidental contact
- Tune main trigger force to cat bite or pounce threshold (not just weight)
- FSR without ADC/comparator needs external circuit - prefer simple switches for $1

Cat Welfare:
- Simulator is approximate - real-world distances may differ from simulation
- Sonar has limited field-of-view - add side sensors to prevent wall crashes during pivots
- Current speed limit: 0.4 m/s (safe starting point)
- Supervise all interactions - never leave unattended with cats involved

---

## Understanding the RL System

How It Works:

1. Observation Space (9 dimensions):
   - Cat visibility (is cat in camera FOV?)
   - Cat bearing (left or right from center)
   - Cat proximity (how close)
   - Changes since last frame
   - Wall distance (forward clearance)
   - Recent actions (for smoothness)

2. Action Space (2 values, -1 to 1):
   - `action[0]` maps to throttle (wheel speed)
   - `action[1]` maps to steer (left or right rotation)

3. Reward Function:
   - `R_ALIVE` (+0.05) for surviving each step
   - `R_ENGAGE` (+0.10) when cat visible in optimal range
   - `R_BLOCKED` (-0.2) if sonar detects obstacle
   - `R_CAUGHT` (-10) negative reward on catch (terminal event)
   - `R_JERK` (-0.02) for sudden action changes

Training Pipeline:

Simulator Training -> Transfer to Real Car (Baseline)
                     Collect RL Data / Scripted Chase-Flee Behavior
                        |                         |
                        v                         v
            Real Episodes Fine-tuned <- Policy Iteration Cycle
                           |
                Improved Catch Rate and Safety

---

## Game Flow

### Power On
1. Owner slides the filled Kong pod into the rear tail dock until the SG90 locking pin engages
2. Owner squeezes side nape sensors (car has no separate power button)
3. Car powers up with motors stopped, ready for detection
4. System waits for cat to enter FOV

### Gameplay  
5. Car chases cat while avoiding walls and obstacles
6. Cat bites/presses main nape area -> triggers catch event
7. Motors stop, system waits briefly (`SETTLE_S`)
8. SG90 retracts the locking pin so the Kong pod slides straight back off the tail
9. Cat works the detached puzzle pod for treats (keeping kibble and saliva away from electronics)
10. Re-dock the pod and reset for the next catch or owner activation

Catch vs Fake Catch:
- Hold-time detection (`NAPE_HOLD_S = 0.05s`) rejects accidental bumps
- Single nape trigger allows false positives - consider dual sensors later
- Manually approve or reject episodes via `run_car.py` prompt

---

## Calibration Notes

Measure Your Hardware:

Add these measurements to `config.py`:

`CAR_TOP` = actual max speed in m/s - MEASURE!
`WHEELBASE` = distance between motor centers in meters - MEASURE! (`0.12` default)
`SONAR_MAX_M` = scale factor for sonar readings - CALIBRATE
`CATCH_RADIUS` = catch trigger distance from cat center in meters - ADJUST

Camera Calibration:

Simulator uses `CAMERA_SIZE = (640, 480)` but real detection resolution matters. YOLO inference at 320px vs 640px affects FPS and accuracy. Measure actual cat detection confidence threshold with your camera setup.

Control Loop Latency:

Target is 10 Hz control frequency (`CONTROL_HZ = 10`). If latency logs show greater than 50ms average, consider lower resolution image processing, AI accelerator if available, or reduce to 5 Hz if needed (slower but safer).

---

## Metrics to Track

Simulator: Survival time per episode, catch success rate
Real Car: Catch rate per hour, average latency per control step, episodes approved or rejected and why
Comparisons: Old policy versus new policy performance on saved logs

---

## Training Guide

### Phase 1: Setup and Dependencies

On laptop development machine:
```bash
pip install -r requirements-laptop.txt
```

On Raspberry Pi (deployment target):
```bash
sudo apt install python3-picamera2 python3-gpiozero python3-lgpio
python3 -m venv --system-site-packages .venv && source .venv/bin/activate
pip install -r requirements-pi.txt
```

### Phase 2: Train Baseline Policy in Simulator (~3-5 minutes)

Navigate to repository root:
```bash
cd /path/to/rat-racer
python train_baseline.py --steps 50000 --out baseline_policy --compare
```

Output produces `baseline_policy.zip` file containing trained SAC model.

### Phase 3: Deploy to Hardware and Collect Episodes

Upload policy file to Raspberry Pi:
```bash
scp baseline_policy.zip pi@your-pi-ip:/path/to/rat-racer/
```

On Pi, test and collect episodes:
```bash
source .venv/bin/activate
python run_car.py --policy baseline_policy.zip
```

Hardware operation sequence:
1. Dock Kong pod and squeeze nape sensors to power on car
2. Wait for cat to enter camera field of view  
3. Cat triggers catch event via main area sensor
4. Motors stop, system waits for safety timeout (`SETTLE_S = 1.0`)
5. SG90 retracts locking pin; Kong pod slides straight back off the tail
6. Press stop button or hold nape sensors to exit

Episodes save as `logs/*.npz` for fine-tuning.

### Phase 4: Fine-Tune with Real Data

Copy episode logs from Pi to laptop:
```bash
scp -r pi@your-pi-ip:/path/to/rat-racer/logs/ /local/path/to/logs/
```

Fine-tune policy on laptop:
```bash
python finetune.py --policy baseline_policy.zip \
                    --logs-dir logs \
                    --updates 2000 \
                    --out policy_improved
```

Output produces `policy_improved.zip` file.

### Phase 5: Evaluate Improved Policy

Test on hardware:
```bash
python run_car.py --policy policy_improved.zip
```

Compare performance using generated metadata files.

---

### Training Workflow Summary

1. Train baseline in simulator: `python train_baseline.py --steps 50000`
2. Deploy to Pi, collect episodes via `run_car.py --policy baseline_policy.zip`
3. Copy logs to laptop: `scp -r pi-logs/ ./logs/`
4. Fine-tune: `python finetune.py --policy baseline_policy.zip --updates 2000`
5. Evaluate and collect additional episodes for next iteration

**Expected Performance Progression:**
- Baseline (scripted): 10-20% catch rate  
- After simulator training: 25-40% catch rate
- After ~1,000 real steps: 35-50% catch rate  
- After ~5,000 real steps: 50-70% catch rate

---

### Hardware Calibration

Add measurements to `ratcar/config.py` after first run:

```python
CAR_TOP = 0.4              # Max speed in m/s at PWM 1.0 - measure on hardwood floor
WHEELBASE = 0.12           # Distance between wheel motor centers in meters  
SONAR_MAX_M = 5.0          # Maximum sonar range scale factor - calibrate with tape
CATCH_RADIUS = 0.18        # Catch trigger distance from cat center - adjust based on testing
CONFIDENCE = 0.4           # Cat detection confidence threshold - lower to 0.3 if needed
```

Measurement procedures:
- `CAR_TOP`: Time car traveling 1 meter at full throttle on hardwood floor
- `WHEELBASE`: Measure physical distance between left and right wheel motor centers
- `SONAR_MAX_M`: Test maximum reliable sonar reading, calibrate with tape measurement
- `CATCH_RADIUS`: Adjust based on observed catch trigger point during testing

---

### Safety Requirements

- Physical power switch installed (watchdog timer recommended but optional)
- Motor driver pull-down verified for hardware fail-safe operation
- HC-SR04 ECHO pin outputs 5V - use voltage divider to convert to 3.3V before connecting to Pi GPIO
- Test motor directions with wheels OFF ground before powering motors
- Battery connections secure and properly insulated from accessible areas

Cat welfare:
- Speed limited to 0.4 m/s during training phase
- Simulator approximates real-world physics - real distances differ from simulation
- Sonar field-of-view limitations - side sensors required for wall avoidance during pivots  
- Supervise all interactions; never leave unattended around cats or people

---

### Configuration Reference

Motor parameters:
```python
LEFT_MOTOR = (5, 6)       # GPIO BCM pins for left motor (forward, backward)
RIGHT_MOTOR = (13, 19)    # GPIO BCM pins for right motor (forward, backward)
MAX_SPEED = 0.4           # PWM throttle maximum - hard cap from 0 to 1
```

Sensor configuration:
```python
SONAR_TRIG, SONAR_ECHO = 23, 24      # HC-SR04 trigger and echo pins
STOP_DISTANCE_M = 0.20                # Obstacle avoidance threshold in meters
NAPE_PIN = 21                         # Nape sensor GPIO pin (active LOW with comparator)
NAPE_HOLD_S = 0.05                    # Minimum hold time to reject accidental bumps (seconds)
SERVO_PIN = 18                        # Angular servo for Kong pod release pin
SERVO_LOCKED_DEG = 0                  # Pin engaged (pod locked in dock)
SERVO_RELEASE_DEG = 90                # Pin retracted (pod slides straight back)
RELEASE_HOLD_S = 1.0                  # Time to keep pin retracted after catch
```

Stop control:
```python
STOP_BUTTON = 26       # GPIO pin for physical stop button (connected to GND)
```

Reward configuration:
```python
R_ALIVE = 0.05                 # Survival reward per timestep  
R_ENGAGE = 0.10                # Cat visible at optimal range bonus
ENGAGE_RANGE = (0.3, 0.7)      # Proximity units for engagement threshold
R_CAUGHT = -10.0               # Terminal penalty on catch event
R_BLOCKED = -0.2               # Sonar obstacle detection penalty
R_JERK = -0.02                 # Smoothness penalty for action changes
```

---

### Troubleshooting

Motor issues:
- Car won't move: Verify motor direction by testing with wheels off ground; swap PWM pins if motors reverse
- Check battery voltage has sufficient capacity under load  
- Confirm GPIO pin assignments match `config.py` definitions

Sonar calibration:
- Readings incorrect: HC-SR04 ECHO outputs 5V - MUST use voltage divider to convert to 3.3V
- Verify trigger pulse timing (approximately 10μs low, wait for echo return)
- Maximum range may differ from datasheet specification - calibrate with physical tape measurement

Camera detection:
- Cat not detected in camera feed: Lower `CONFIDENCE` threshold in config to 0.3
- Increase image processing resolution to 480px if detection quality poor
- Verify camera capture stream and YOLO model loading function correctly before testing

RL policy performance:
- Policy not improving after training sessions: Check reward structure in `logic.py` - catch penalty may be too harsh (-10 is terminal event)
- Compare simulated versus real performance metrics to identify discrepancies  
- Add exploration during initial episodes with `--explore` flag to encourage varied behaviors

Training buffer requirements:
- "No episode logs found" error: Collect real episodes first via `run_car.py`; ensure at least 500 steps minimum before attempting fine-tuning
- Training buffer too small warning: Collect more episodes - target 1,000+ total steps for stable fine-tuning results

---

### Code Structure Reference

`ratcar/` module structure:
```
ratcar/
├── config.py        # All tunables (motor speeds, pins, rewards)
├── hardware.py      # GPIOZero drivers (motors, sonar, camera, servo)
├── state.py         # Observation builder and normalization functions  
├── logic.py         # Action mapping to wheel control; reward calculation
├── sim.py           # 2D gymnasium environment for simulator training
├── policies.py      # Scripted baseline behavior and SAC policy loading
└── __init__.py

cad/
└── build_rat_racer_cad.py  # CadQuery generator for STEP & STL parts

tests/               # Unit tests for logic functions, config validation
logs/                # Episode data storage (npz files for fine-tuning)
```

Key functions:
- `run_car.py`: Main entry point for real car episode execution
- `train_sim.py`: Trains SAC policy in ChaseEnv simulator environment  
- `finetune.py`: Merges real-world episode logs into replay buffer, retrains improved policy
- `ratcar/state.update()`: Builds normalized observation vector from raw sensor data

---

### Training Documentation Location

Comprehensive training documentation and progress tracking files stored here:
- Main guide: `/Desktop/Agents/Coding/.opencode/state/plans/rat-racer-training-guide.md`
- Cycle logs: Same directory under `plans/` subfolder

Working repository maintains all code and scripts; agent workflow documentation stored separately.

---

## License and Credits

This is a hobby robotics project for cat entertainment. Built with love and some fear of cats! For those who enjoy teaching AI to play games in the physical world.

**Disclaimer:** Never leave this car unattended around cats or people. The rat in rat-racer is intentional - it is also good for catching rats when needed!
