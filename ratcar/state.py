"""Observation builder shared by the simulator and the real car."""
from dataclasses import dataclass
import numpy as np
from . import config as C

OBS_DIM = 9

@dataclass
class Detection:
    bearing: float    # -1 (left edge) .. 1 (right edge)
    proximity: float  # 0 (far) .. 1 (very close), from box height

class StateBuilder:
    def __init__(self):
        self.reset()

    def reset(self):
        self.last = Detection(0.0, 0.0)
        self.since_seen = 5.0
        self.visible_prev = False

    def update(self, det, sonar_m, prev_action):
        """Build the normalized observation and track detection changes and visibility loss."""
        dt = 1.0 / C.CONTROL_HZ
        d_bear = d_prox = 0.0
        if det is not None:
            if self.visible_prev:
                d_bear = det.bearing - self.last.bearing
                d_prox = det.proximity - self.last.proximity
            self.last, self.since_seen = det, 0.0
        else:
            self.since_seen = min(self.since_seen + dt, 5.0)
        self.visible_prev = det is not None
        obs = [float(det is not None), self.last.bearing, self.last.proximity,
               d_bear, d_prox, self.since_seen / 5.0,
               min(sonar_m, C.SONAR_MAX_M) / C.SONAR_MAX_M,
               prev_action[0], prev_action[1]]
        return np.clip(np.array(obs, dtype=np.float32), -1.0, 1.0)
