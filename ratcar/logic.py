"""Action mapping, safety and reward (no hardware imports)."""
import numpy as np
from . import config as C

def to_wheels(action):
    """action = [throttle, steer], each -1..1. Throttle maps to 0..1:
    no reversing, because there is no rear distance sensor."""
    throttle = (float(np.clip(action[0], -1, 1)) + 1) / 2
    steer = float(np.clip(action[1], -1, 1))
    left, right = throttle + 0.5 * steer, throttle - 0.5 * steer
    return tuple(float(np.clip(v, -1, 1)) * C.MAX_SPEED for v in (left, right))

def safety_filter(wheels, sonar_m):
    """Overrides the policy. Near an obstacle, only pivot in place."""
    if sonar_m >= C.STOP_DISTANCE_M:
        return wheels, False
    direction = 1.0 if wheels[0] >= wheels[1] else -1.0
    turn = 0.5 * C.MAX_SPEED * direction
    return (turn, -turn), True

def reward(det, caught, blocked, action, prev_action):
    """Compute the step reward from survival, detection, blockage, motion, and catch state."""
    r = C.R_ALIVE
    if det and C.ENGAGE_RANGE[0] <= det.proximity <= C.ENGAGE_RANGE[1]:
        r += C.R_ENGAGE
    if blocked:
        r += C.R_BLOCKED
    r += C.R_JERK * float(np.abs(np.subtract(action, prev_action)).sum())
    if caught:
        r += C.R_CAUGHT
    return float(r)
