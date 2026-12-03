"""2D chase simulator with randomized cat speed, lag and detection noise."""
from collections import deque
import numpy as np
import gymnasium as gym
from gymnasium import spaces
from . import config as C
from .state import StateBuilder, Detection, OBS_DIM
from .logic import to_wheels, safety_filter, reward

ROOM = 4.0               # square room, metres
FOV = np.radians(100)    # match your lens
CAR_TOP = 1.0            # m/s at PWM 1.0: MEASURE on your car
WHEELBASE = 0.12         # m
CATCH_RADIUS = 0.18

class ChaseEnv(gym.Env):
    def __init__(self):
        self.observation_space = spaces.Box(-1, 1, (OBS_DIM,), np.float32)
        self.action_space = spaces.Box(-1, 1, (2,), np.float32)
        self.state = StateBuilder()

    def reset(self, *, seed=None, options=None):
        """Reset the room and agents at randomized positions, then return the initial observation."""
        super().reset(seed=seed)
        rng = self.np_random
        self.car = rng.uniform(0.5, ROOM - 0.5, 2)
        self.heading = rng.uniform(-np.pi, np.pi)
        for _ in range(100):
            self.cat = rng.uniform(0.2, ROOM - 0.2, 2)
            if np.linalg.norm(self.cat - self.car) > 1.0:
                break
        self.cat_speed = rng.uniform(0.2, 0.7)
        lag = int(rng.integers(2, 7))
        self.seen_by_cat = deque([self.car.copy()] * lag, maxlen=lag)
        self.motor_gain = rng.uniform(0.7, 1.2, 2)
        self.prev = np.zeros(2, np.float32)
        self.steps = 0
        self.state.reset()
        det = self._detect()
        return self.state.update(det, self._sonar(), self.prev), {}

    def _sonar(self):
        """Estimate clearance to the nearest wall in the car's forward direction."""
        d = np.array([np.cos(self.heading), np.sin(self.heading)])
        hits = [((ROOM if d[i] > 0 else 0) - self.car[i]) / d[i]
                for i in range(2) if abs(d[i]) > 1e-6]
        if not hits:
            return float(C.SONAR_MAX_M)
        return float(np.clip(min(hits), 0, C.SONAR_MAX_M))

    def _detect(self):
        """Simulate cat visibility with field-of-view limits and sensor noise."""
        rel = self.cat - self.car
        ang = np.arctan2(rel[1], rel[0])
        # positive bearing = right side of the image
        off = (self.heading - ang + np.pi) % (2 * np.pi) - np.pi
        if abs(off) > FOV / 2 or self.np_random.random() < 0.1:
            return None
        noise = self.np_random.normal(0, 0.03, 2)
        prox = 0.3 / max(np.linalg.norm(rel), 0.3)
        return Detection(float(np.clip(off / (FOV / 2) + noise[0], -1, 1)),
                         float(np.clip(prox + noise[1], 0, 1)))

    def step(self, action):
        """Advance the car and cat for one control step and return Gym-style results."""
        action = np.asarray(action, np.float32)
        dt = 1.0 / C.CONTROL_HZ
        wheels, blocked = safety_filter(to_wheels(action), self._sonar())
        vl, vr = np.array(wheels) * self.motor_gain * CAR_TOP
        self.heading += (vr - vl) / WHEELBASE * dt
        v = (vl + vr) / 2
        self.car += v * dt * np.array([np.cos(self.heading), np.sin(self.heading)])
        self.car = np.clip(self.car, 0.05, ROOM - 0.05)

        self.seen_by_cat.append(self.car.copy())
        to_target = self.seen_by_cat[0] - self.cat
        dist = np.linalg.norm(to_target)
        pace = self.cat_speed * (1.5 if dist < 0.6 else 1.0)  # pounce
        if dist > 1e-6:
            self.cat += to_target / dist * min(pace * dt, dist)
        self.cat += self.np_random.normal(0, 0.01, 2)
        self.cat = np.clip(self.cat, 0, ROOM)

        caught = bool(np.linalg.norm(self.cat - self.car) < CATCH_RADIUS)
        det = self._detect()
        r = reward(det, caught, blocked, action, self.prev)
        self.prev = action.copy()
        self.steps += 1
        timeout = self.steps >= C.EPISODE_SECONDS * C.CONTROL_HZ
        obs = self.state.update(det, self._sonar(), self.prev)
        return obs, r, caught, timeout and not caught, {"caught": caught}
