"""Run episodes on the car and log transitions. Ctrl+C or the button stops."""
import argparse, os, time
import numpy as np
from ratcar import config as C
from ratcar.state import StateBuilder
from ratcar.logic import to_wheels, safety_filter, reward
from ratcar.policies import scripted_flee
from ratcar import hardware as hw

def load_policy(path, explore):
    """Load an SAC policy when provided, otherwise return the scripted flee policy."""
    if path is None:
        return scripted_flee
    from stable_baselines3 import SAC
    model = SAC.load(path, device="cpu")
    return lambda o: model.predict(o, deterministic=not explore)[0]

def run_episode(policy, motors, sonar, nape, dispenser, camera, stop_pressed):
    """Run one real-car episode, filter unsafe motion, and collect replay transitions."""
    motors.stop()
    input("Load or replace the food, put the car down, then press Enter")
    if nape.is_pressed():
        print("Nape sensor is already pressed; check it. Not starting.")
        return None
    nape.reset()

    state = StateBuilder()
    prev = np.zeros(2, np.float32)
    det, _ = camera.detect()
    obs = state.update(det, sonar.read(), prev)
    log = {k: [] for k in ("obs", "action", "reward", "next_obs", "done",
                           "latency")}
    caught, aborted = False, False
    start = time.monotonic()
    try:
        while time.monotonic() - start < C.EPISODE_SECONDS and not caught:
            tick = time.monotonic()
            if stop_pressed():
                aborted = True
                break
            action = np.asarray(policy(obs), np.float32)
            wheels, blocked = safety_filter(to_wheels(action), sonar.read())
            if not nape.caught():
                motors.drive(*wheels)
            if nape.caught():  # also covers a press during drive()
                motors.stop()

            det, _ = camera.detect()
            caught = nape.caught()
            if caught:
                motors.stop()
            r = reward(det, caught, blocked, action, prev)
            prev = action
            nxt = state.update(det, sonar.read(), prev)
            for k, v in zip(log, (obs, action, r, nxt, caught,
                                  time.monotonic() - tick)):
                log[k].append(v)
            obs = nxt
            late = time.monotonic() - tick
            if late > 0.5:  # stalled loop: don't keep driving blind
                motors.stop()
                print(f"Slow control step: {late:.2f}s")
            time.sleep(max(0, 1 / C.CONTROL_HZ - late))
    except KeyboardInterrupt:
        aborted = True
    finally:
        motors.stop()
    # Food is released only for a catch, and only with the motors stopped.
    if caught and not aborted:
        try:
            time.sleep(C.SETTLE_S)
            if not stop_pressed():
                dispenser.release()
        except KeyboardInterrupt:
            aborted = True
    return log, aborted

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--policy", help="SAC .zip; omit for the scripted baseline")
    p.add_argument("--explore", action="store_true")
    a = p.parse_args()
    from gpiozero import Button
    button = Button(C.STOP_BUTTON)
    pressed = {"v": False}
    button.when_pressed = lambda: pressed.update(v=True)  # latched
    policy = load_policy(a.policy, a.explore)
    motors, sonar, camera = hw.Motors(), hw.Sonar(), hw.CatCamera()
    nape, dispenser = hw.NapeSensor(on_press=motors.stop), hw.Dispenser()
    os.makedirs("logs", exist_ok=True)
    try:
        while True:
            pressed["v"] = False
            result = run_episode(policy, motors, sonar, nape, dispenser,
                                 camera, lambda: pressed["v"])
            if result is None:
                continue
            log, aborted = result
            # You are the label check: reject false catches and bad runs.
            if log["reward"] and input("Keep this episode? [y/N] ").lower() == "y":
                path = f"logs/ep_{time.time_ns()}.npz"
                np.savez(path, **{k: np.array(v) for k, v in log.items()})
                print(f"Saved {path} (aborted={aborted}, "
                      f"median step {np.median(log['latency']):.3f}s)")
            if input("Another? [y/N] ").lower() != "y":
                break
    finally:
        motors.stop(); nape.close(); dispenser.close(); camera.close()

if __name__ == "__main__":
    main()
