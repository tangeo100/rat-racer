# Rat car starter

Assumes: Pi 5, 2-wheel differential drive via H-bridge, 1 front CSI camera,
nape switch, food-hatch servo, HC-SR04, stop button. Edit `ratcar/config.py`.

## Laptop
    pip install -r requirements-laptop.txt
    python -m pytest -q
    python train_sim.py            # trains, then compares with the baseline

## Pi
    sudo apt install python3-picamera2 python3-gpiozero python3-lgpio
    python3 -m venv --system-site-packages .venv && source .venv/bin/activate
    pip install -r requirements-pi.txt
    python run_car.py                               # scripted baseline
    python run_car.py --policy policy.zip --explore # collect RL data

Copy `logs/` to the laptop, run `python finetune.py`, copy `policy_real.zip`
back. For the next round use `--policy policy_real.zip`; pass all logs so far.
Use matching library versions on both machines.

## Before a cat is involved
- Test with wheels off the ground; check each motor's direction.
- HC-SR04 ECHO needs a voltage divider. Power motors separately from the Pi,
  with a common ground.
- Add a physical power switch. The software stop button is not enough: a
  frozen program or crash may leave motor outputs in an unknown state. Add a
  motor driver standby pull-down, and ideally a hardware watchdog.
- The sonar sees only forward and can miss soft, angled or low objects,
  including a cat. It does not protect the sides while pivoting.
- Enclose wheels, wires and battery. Always supervise.

## Game flow
Load food, press Enter, play. A nape press stops the motors, waits, then opens
the hatch once. A timeout or abort releases nothing. Replace or add food before
the next game. There is no daily food limit in the code: you control portions.

## Nape sensor and hatch
- Cover the sensor with a firmly attached, chew-resistant pad with no small
  parts or exposed wires. Tune its trigger force to your cat's tap or bite.
- A bare FSR needs an ADC or comparator circuit.
- Keep the servo and hatch linkage enclosed, with no pinch points. Use a
  separate 5V supply for the servo, with a common ground.
- Test servo angles with no cat nearby. gpiozero software PWM can jitter.
- The sim ends a game when the cat gets close; a real press is harder to get.

## Limits
- No manual-drive mode, rear camera or IMU yet. Any held press on the nape
  counts as a catch, so reject false ones when asked to keep the episode.
  A false catch still releases food.
- Check logged `latency`: the loop targets 10 Hz, and YOLO on the Pi CPU may
  be slower. If so, lower CONTROL_HZ and retrain, or use an AI accelerator.
- Simulator values (car speed, cat behavior, proximity vs distance) are
  guesses. Calibrate proximity against your camera.
- Fine-tuning on a small real-only dataset can make the policy worse. Keep
  old policies and compare survival times on the real car.
