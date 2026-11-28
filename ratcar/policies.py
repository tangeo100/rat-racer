import numpy as np

def scripted_flee(obs):
    """Baseline: turn away from the cat, and away from walls."""
    visible, bearing, prox, since, sonar = obs[0], obs[1], obs[2], obs[5], obs[6]
    if sonar < 0.2:
        return np.array([-0.6, 1.0], np.float32)
    if visible:  # cat ahead: turn hard away from its side
        return np.array([0.0, -1.0 if bearing >= 0 else 1.0], np.float32)
    if since < 0.2:  # just turned away: run
        return np.array([1.0, 0.0], np.float32)
    return np.array([0.2, 0.2], np.float32)
