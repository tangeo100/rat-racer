"""Run on your laptop: add real episodes to a replay buffer and update SAC."""
import argparse, glob
import numpy as np
from stable_baselines3 import SAC
from stable_baselines3.common.logger import configure
from ratcar.sim import ChaseEnv

p = argparse.ArgumentParser()
p.add_argument("--policy", default="policy.zip")
p.add_argument("--logs", default="logs/*.npz")
p.add_argument("--updates", type=int, default=1000)
p.add_argument("--out", default="policy_real")
a = p.parse_args()

files = sorted(glob.glob(a.logs))
if not files:
    raise SystemExit("No episode logs found")
# The sim replay buffer is not saved, so this buffer holds real data only.
model = SAC.load(a.policy, env=ChaseEnv(), device="cpu",
                 custom_objects={"learning_rate": 1e-4})
model.set_logger(configure(None, []))
for f in files:
    d = np.load(f)
    for i in range(len(d["reward"])):
        # Only a catch is terminal; timeouts and aborts still bootstrap.
        model.replay_buffer.add(d["obs"][i][None], d["next_obs"][i][None],
                                d["action"][i][None], np.array([d["reward"][i]]),
                                np.array([d["done"][i]]), [{}])
n = model.replay_buffer.size()
if n < 1000:
    raise SystemExit(f"Only {n} real steps; collect at least 1000 first")
model.train(gradient_steps=a.updates, batch_size=256)
model.save(a.out)
print(f"Trained on {n} real steps -> {a.out}.zip")
