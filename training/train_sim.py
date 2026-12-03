"""Pretrain SAC in the simulator and compare it with the scripted baseline."""
import argparse
import numpy as np
from stable_baselines3 import SAC
from ratcar.sim import ChaseEnv
from ratcar.policies import scripted_flee

def evaluate(policy, episodes=50):
    """Measure policy survival time and catch count across simulator episodes."""
    env, times, catches = ChaseEnv(), [], 0
    for ep in range(episodes):
        obs, _ = env.reset(seed=10_000 + ep)
        done = False
        while not done:
            obs, _, term, trunc, info = env.step(policy(obs))
            done = term or trunc
        times.append(env.steps / 10)
        catches += info["caught"]
    return f"avg survival {np.mean(times):.1f}s, caught {catches}/{episodes}"

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--steps", type=int, default=200_000)
    p.add_argument("--out", default="policy")
    a = p.parse_args()
    model = SAC("MlpPolicy", ChaseEnv(), policy_kwargs={"net_arch": [64, 64]},
                buffer_size=200_000, verbose=1, seed=0)
    model.learn(a.steps)
    model.save(a.out)
    print("scripted:", evaluate(scripted_flee))
    print("SAC:     ", evaluate(lambda o: model.predict(o, deterministic=True)[0]))
