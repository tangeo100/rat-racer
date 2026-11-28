"""All tunables. Pins are BCM numbers: change them to match your wiring."""
CONTROL_HZ = 10
EPISODE_SECONDS = 60

# Motor driver (e.g. TB6612FNG / L298N): (forward_pin, backward_pin)
LEFT_MOTOR = (5, 6)
RIGHT_MOTOR = (13, 19)
MAX_SPEED = 0.6              # hard PWM cap, 0..1

# HC-SR04. ECHO is 5V: use a voltage divider before the Pi pin!
SONAR_TRIG, SONAR_ECHO = 23, 24
SONAR_MAX_M = 2.0
STOP_DISTANCE_M = 0.20

STOP_BUTTON = 26             # button to GND

# Nape sensor: a switch (or FSR + comparator, active LOW) between pin and GND.
# The Pi has no analog input, so a bare FSR needs an ADC or comparator.
NAPE_PIN = 21
NAPE_HOLD_S = 0.05           # must stay pressed this long (rejects bumps)

# Food release servo. TUNE the angles for your hatch.
SERVO_PIN = 18
SERVO_CLOSED_DEG = 0
SERVO_OPEN_DEG = 90
SETTLE_S = 1.0               # motors stopped this long before release
HATCH_OPEN_S = 1.0

CAMERA_SIZE = (640, 480)
DETECTOR_MODEL = "yolov8n.pt"
CAT_CLASS_ID = 15            # COCO "cat"
CONFIDENCE = 0.4

# Rewards
R_ALIVE = 0.05
R_ENGAGE = 0.10              # cat visible at a "teasing" distance
ENGAGE_RANGE = (0.3, 0.7)    # in proximity units, see state.py
R_CAUGHT = -10.0
R_BLOCKED = -0.2
R_JERK = -0.02
