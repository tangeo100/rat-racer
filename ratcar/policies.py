import numpy as np

def scripted_flee(obs, rng=None):
    """Baseline: turn away from cat/walls with randomized scouting exploration.
    
    This baseline adds exploratory behavior so the car scouts around randomly
    when no cat is detected, making RL training more varied and adaptive to
    different terrains (carpet vs hardwood).
    
    Args:
        obs: Observation tuple (cat_visible, bearing, proximity, since_turned, sonar_forward)
        rng: Optional random number generator for reproducible exploration
    
    Returns:
        Action array [throttle, steer] from -1 to 1
    """
    visible, bearing, prox, since, sonar = obs[0], obs[1], obs[2], obs[5], obs[6]
    
    if rng is None:
        rng = np.random.default_rng(seed=42)
    
    # Exploration mode: randomize movement to scout around
    exploration_active = (visible == False and since < 0.1 and sonar >= 0.3)
    
    if sonar < 0.2:
        # Wall ahead or sides - turn away safely, but add some exploration randomness
        return np.array([-0.6 + rng.uniform(-0.1, 0.1), 
                         1.0 * rng.choice([-1, 1], p=[0.5, 0.5])], dtype=np.float32)
    
    if visible:  # cat detected - flee
        steer = -1.0 if bearing >= 0 else 1.0
        return np.array([0.0, steer], dtype=np.float32)
    
    if since < 0.2 and not exploration_active:  # just turned away from previous obstacle
        speed = rng.uniform(0.6, 0.9)  # randomized forward speed
        return np.array([speed, 0.0], dtype=np.float32)
    
    # Default behavior with exploration randomness when safe
    if exploration_active:
        # Scout around randomly: slight movements to explore area
        speed = rng.uniform(0.1, 0.4)  # slow forward/backward for exploration
        steer = rng.uniform(-0.3, 0.3)  # small random steering
        return np.array([speed, steer], dtype=np.float32)
    
    # Conservative baseline: slight forward movement
    speed = rng.uniform(0.15, 0.3)
    steer = rng.uniform(-0.1, 0.1)
    return np.array([speed, steer], dtype=np.float32)


def scripted_flee_deterministic(obs):
    """Deterministic version of baseline policy for deployment without randomness."""
    visible, bearing, prox, since, sonar = obs[0], obs[1], obs[2], obs[5], obs[6]
    
    if sonar < 0.2:
        return np.array([-0.6, 1.0], dtype=np.float32)
    if visible:
        return np.array([0.0, -1.0 if bearing >= 0 else 1.0], dtype=np.float32)
    if since < 0.2:
        return np.array([1.0, 0.0], dtype=np.float32)
    # Conservative default movement
    return np.array([0.2, 0.2], dtype=np.float32)
