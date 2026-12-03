"""Quick-start baseline training with exploration.

This trains SAC in the simulator with 50k steps, then compares against
the randomized exploratory baseline policy for territory scouting.
"""
import argparse
import numpy as np
from stable_baselines3 import SAC
from ratcar.sim import ChaseEnv
from ratcar.policies import scripted_flee, scripted_flee_deterministic

def evaluate(policy_func, name="Policy", episodes=50):
    """Measure survival time across simulator episodes."""
    env, times = ChaseEnv(), []
    
    # Seed each episode differently for variety
    seed_base = 10_000 if hasattr(policy_func, '__call__') else 0
    
    for ep in range(episodes):
        obs, _ = env.reset(seed=seed_base + ep)
        done = False
        
        while not done:
            action = policy_func(obs)
            if callable(action):
                obs, _, term, trunc, info = env.step(action)
            else:
                break  # Already a callable wrapper
            done = term or trunc
        
        times.append(env.steps / 10)
    
    avg_survival = np.mean(times) if times else 0
    return f"{name}: avg survival {avg_survival:.2f}s ({episodes} episodes)"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Quick-start SAC baseline training")
    p.add_argument("--steps", type=int, default=50_000, help="Training steps (default: 50k)")
    p.add_argument("--out", default="baseline_policy", help="Output policy filename")
    p.add_argument("--compare", action="store_true", help="Compare against baseline exploration policy")
    a = p.parse_args()
    
    print("=" * 60)
    print("Rat Racer - Quick Baseline Training")
    print("=" * 60)
    print(f"Training for {a.steps:,} steps...")
    print("-" * 60)
    
    # Create SAC model
    model = SAC(
        "MlpPolicy", 
        ChaseEnv(), 
        policy_kwargs={"net_arch": [64, 64]},
        buffer_size=200_000,
        verbose=1,
        seed=0,
        learning_rate=3e-4,
        gamma=0.99,
    )
    
    # Train
    print(f"\nTraining SAC model...")
    model.learn(a.steps)
    
    # Save trained policy
    model.save(a.out)
    print(f"\n✓ Saved trained policy to: {a.out}.zip")
    
    # Evaluate against baseline
    print("\n" + "=" * 60)
    print("Evaluating Policies in Simulator")
    print("=" * 60)
    
    eval1 = evaluate(lambda o: scripted_flee_deterministic(o), name="Deterministic Baseline")
    print(eval1)
    
    if a.compare:
        from ratcar.policies import scripted_flee
        eval2 = evaluate(lambda o: scripted_flee(o), name="Exploratory Baseline (Randomized)")
        print(eval2)
    
    eval3 = evaluate(
        lambda o: model.predict(o, deterministic=True)[0], 
        name="Trained SAC Policy"
    )
    print(eval3)
    
    print("=" * 60)
    print(f"\n✓ Training complete! Policy saved as {a.out}.zip")
    print("Next steps:")
    print(f"  1. Upload to Pi: python run_car.py --policy {a.out}.zip")
    print("  2. Run real episodes and fine-tune on laptop")
    print("=" * 60)
