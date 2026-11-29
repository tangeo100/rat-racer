# Rat Racer - Self-Driving Cat Catcher

A small autonomous vehicle that uses reinforcement learning to chase and catch cats. Built with cost-conscious, safety-first design principles.

## What You're Building

A robot car equipped with:
- 3 ultrasonic distance sensors for spatial awareness (front + 2 sides)
- Computer vision camera for cat detection
- Nape pressure sensor(s) for ON/OFF toggle and catch confirmation
- Servo-operated food hatch to reward successful catches
- RL agent (SAC policy) that learns when to chase, flee from walls, and position optimally

Mission: Train the car to behave like a rat with good spatial awareness - detect obstacles in all directions, approach cats cautiously, and avoid crashing into walls.

---

## Hardware Budget ($50 without Pi)

This design uses ultrasonic HC-SR04 sensors because they are extremely cheap (~$3-5 each), reliable for obstacle detection, work with all materials (cats, furniture, walls), and easy to calibrate.

### Bill of Materials (BOM)

| Component | Qty | Cost Each | Total | Notes |
|-----------|-----|-----------|-------|-------|
| HC-SR04 ultrasonic sensor | 3 | $3-5 | $9-15 | Front + 2 sides |
| Voltage divider resistors (1kOhm, 10kOhm) | - | $2-3 | $2-3 | For 5V to 3.3V conversion |
| L298N or TB6612FNG motor driver | 1 | $6-8 | $6-8 | Controls motors |
| DC continuous rotation motors (12V) | 2 | $5-8 | $10-16 | Small, approximately 1/8 HP |
| Battery (7.4V LiPo or NiMH pack) | 1 | $12-20 | $12-20 | Match motor voltage |
| Angular servo (for hatch) | 1 | $3-5 | $3-5 | Standard SG90 works |
| Tactile switches or FSR + comparator (nape) | 2-4 | $0.50-$8 | $1-15 | Side triggers and main catch sensor |
| Wiring, breadboard, connectors | - | - | $5-8 | Molex, JST, pins |
| Chassis (PVC/acrylic/cardboard) | - | - | $5-10 | DIY preferred |
| TOTAL | | | $43-79 | Varies by sourcing |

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

Install Python dependencies: pip install -r requirements-laptop.txt

Run tests: python -m pytest -q

Train in simulator (compare with baseline): python train_sim.py --steps 200000 --out policy

### Raspberry Pi (Final Car or Test Rig)

Install Pi camera libraries: sudo apt install python3-picamera2 python3-gpiozero python3-lgpio

Create virtual environment: python3 -m venv --system-site-packages .venv && source .venv/bin/activate

Install dependencies: pip install -r requirements-pi.txt

Scripted baseline for testing: python run_car.py

Load trained policy and explore (collect RL data): python run_car.py --policy policy.zip --explore

### Transfer Between Machines

1. Copy logs/ from Pi to laptop
2. Run python finetune.py on laptop (add real episodes to buffer)
3. Save updated model as policy_real.zip
4. Copy policy_real.zip back to Pi for next iteration

Important: Use matching library versions (torch, stable-baselines3, ultralytics) on both machines!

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
- Enclose wheels, wires, battery in protective housing
- Secure servo linkage - no pinch points for cats/human fingers

Sensor Safety:
- HC-SR04 ECHO pin outputs 5V - use voltage divider before connecting to Pi (3.3V max)
- Forward-facing only with single sensor: adds approximately $2 parts, 1-minute wiring
- Side sensors increase crash risk during sharp turns - calibrate carefully at first

**Nape Sensor (ON/OFF Toggle)**:
- The nape is a dual-purpose switch:
  * **Side sensors**: Owner squeezes to POWER ON the car
  * **Main area sensor**: Cat bites to trigger "catch" and stop motors
- When catch triggered: Motors stop -> wait -> open hatch -> release food -> reset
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
   - action[0] maps to throttle (wheel speed)
   - action[1] maps to steer (left or right rotation)

3. Reward Function:
   - R_ALIVE (+0.05) for surviving each step
   - R_ENGAGE (+0.10) when cat visible in optimal range
   - R_BLOCKED (-0.2) if sonar detects obstacle
   - R_CAUGHT (-10) negative reward on catch (terminal event)
   - R_JERK (-0.02) for sudden action changes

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
1. Owner squeezes side nape sensors (car has no separate power button)
2. Car powers up with motors stopped, ready for detection
3. System waits for cat to enter FOV

### Gameplay  
4. Car chases cat while avoiding walls and obstacles
5. Cat bites main nape area -> triggers catch event
6. Motors stop, system waits briefly (safety timeout)
7. Hatch servo opens and closes to release food
8. Reset ready for next catch or next owner activation

Catch vs Fake Catch:
- Hold-time detection (NAPE_HOLD_S = 0.05s) rejects accidental bumps
- Single nape trigger allows false positives - consider dual sensors later
- You manually approve or reject episodes via run_car.py prompt

---

## Calibration Notes

Measure Your Hardware:

Add these measurements to config.py:

CAR_TOP = actual max speed in m/s - MEASURE!
WHEELBASE = distance between motor centers in meters - MEASURE!
SONAR_MAX_M = scale factor for sonar readings - CALIBRATE
CATCH_RADIUS = catch trigger distance from cat center in meters - ADJUST

Camera Calibration:

Simulator uses CAMERA_SIZE = (640, 480) but real detection resolution matters. YOLO inference at 320px vs 640px affects FPS and accuracy. Measure actual cat detection confidence threshold with your camera setup.

Control Loop Latency:

Target is 10 Hz control frequency (CONTROL_HZ = 10). If latency logs show greater than 50ms average, consider lower resolution image processing, AI accelerator if available, or reduce to 5 Hz if needed (slower but safer).

---

## Metrics to Track

Simulator: Survival time per episode, catch success rate
Real Car: Catch rate per hour, average latency per control step, episodes approved or rejected and why
Comparisons: Old policy versus new policy performance on saved logs

---

## Next Steps for Improvement

1. Add side sonar sensors - implement obstacle detection left and right
2. Multiple nape triggers - require simultaneous press on multiple points for safety
3. Visual wall following - use camera to estimate wall position and stay safe
4. Gradual speed ramping - RL learns smooth acceleration instead of max-speed jumps

---

## Code Structure

ratcar/ directory:
  config.py - All tunables (speed, pins, rewards)
  hardware.py - GPIOZero drivers (motors, sonar, camera, servo)
  state.py - Observation builder (observation normalization)
  logic.py - Action mapping and reward calculation
  sim.py - 2D gymnasium environment for training
  policies.py - Baseline scripted behavior and RL policies
  __init__.py

tests/ directory: Unit tests for logic, config validation
logs/ directory: Episode data (.npz files for fine-tuning)

Key Functions:

run_car.py - Main entry point for real car episodes
train_sim.py - Train SAC policy in simulator
finetune.py - Fine-tune on laptop with real episode logs
ratcar/state.update() - Build normalized observation from raw sensor data

---

## Troubleshooting

Car won move: Check motor direction (test wheels off ground, swap PWM if needed), verify battery has enough voltage, confirm GPIO pins match config.py assignments.

Sonar readings wrong: HC-SR04 ECHO outputs 5V - MUST use voltage divider! Check trigger pulse timing (should be approximately 10us low, wait for echo). Max range may differ from datasheet - measure with tape.

Cat not detected: Lower CONFIDENCE threshold in config, increase imgsz to 480 if detection poor, verify camera capture and model loading work.

RL policy not improving: Check reward structure (catch penalty too harsh?), compare simulated vs real performance metrics, add more exploration with --explore flag initially.

---

## License and Credits

This is a hobby robotics project for cat entertainment. Built with love and some fear of cats! For those who enjoy teaching AI to play games in the physical world.

Disclaimer: Never leave this car unattended around cats or people. The rat in rat-racer is intentional - it is also good for catching rats when needed!
