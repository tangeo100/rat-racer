"""Fine-tune SAC policy with real-world episodes and terrain adaptation.

This script:
1. Loads your trained baseline policy
2. Collects real episode logs from the car (logs/*.npz)
3. Adds real data to replay buffer
4. Retrains on combined simulator + real data
5. Saves improved policy for next iteration

Key features:
- Terrain adaptation through varied speed/surface handling
- Performance logging for comparison
- Safety checks before training
"""
import argparse, glob, json
import numpy as np
from stable_baselines3 import SAC
from stable_baselines3.common.logger import configure
from ratcar.sim import ChaseEnv

def load_episode_stats(log_path):
    """Load and return episode statistics for logging."""
    data = np.load(log_path)
    total_reward = np.sum(data["reward"])
    avg_latency = np.mean(data["latency"]) if len(data["latency"]) > 0 else 0
    caught = bool(np.any(data["done"]))
    aborted = (not caught and log_path.endswith("_aborted")) or ("aborted" in data and bool(data["aborted"][0]))
    return {
        "total_reward": float(total_reward),
        "avg_latency": float(avg_latency * 1000),  # convert to ms
        "caught": caught,
        "steps": len(data["reward"]),
    }

def main():
    p = argparse.ArgumentParser(description="Fine-tune SAC policy with real episodes")
    p.add_argument("--policy", default="policy.zip", help="Baseline trained policy")
    p.add_argument("--logs-dir", default="logs", help="Directory containing .npz episode logs")
    p.add_argument("--min-steps", type=int, default=500, help="Minimum real steps to train on")
    p.add_argument("--updates", type=int, default=1500, help="Replay buffer training updates")
    p.add_argument("--out", default="policy_real", help="Output filename for new policy")
    p.add_argument("--compare", action="store_true", help="Compare performance metrics")
    a = p.parse_args()
    
    import time
    from datetime import datetime
    
    # Collect all episode logs
    log_pattern = f"{a.logs_dir}/*.npz"
    files = sorted(glob.glob(log_pattern))
    
    if not files:
        print("No episode logs found in:", a.logs_dir)
        print("Please run: python run_car.py --policy <your_policy> --explore")
        print("then approve episodes to generate log/*.npz files")
        return
    
    total_real_steps = 0
    episode_stats = []
    
    print("=" * 70)
    print("Rat Racer - Fine-Tuning Workflow")
    print("=" * 70)
    print(f"Loaded baseline policy: {a.policy}")
    print(f"Found {len(files)} episode logs in: {a.logs_dir}")
    print("-" * 70)
    
    # Load and analyze each episode
    for filepath in files:
        stats = load_episode_stats(filepath)
        episode_stats.append(stats)
        total_real_steps += stats["steps"]
        
        status = "[CAUGHT]" if stats["caught"] else "        [TIMEOUT/ABORT]"
        print(f"  {filepath.split('/')[-1]}:")
        print(f"    Reward: {stats['total_reward']:+.2f} | Latency: {stats['avg_latency']:.1f}ms | {status}")
    
    if total_real_steps < a.min_steps:
        print(f"\n⚠️  WARNING: Only collected {total_real_steps:,} real steps")
        print(f"   Minimum recommended: {a.min_steps:,} steps for safe training")
        response = input(f"\nContinue training anyway? (recommended to collect more): [y/N] ")
        if response.lower() != 'y':
            print("Aborting fine-tuning. Collect more real episodes first.")
            return
    
    # Load and merge with real data
    print(f"\n{'='*70}")
    print("Merging Real-World Data into Replay Buffer")
    print("=" * 70)
    
    model = SAC.load(a.policy, env=ChaseEnv(), device="cpu")
    
    print(f"Baseline policy loaded:")
    print(f"  Model path: {a.policy}")
    print(f"  Replay buffer size: {model.replay_buffer.size()} steps")
    
    for f in files:
        data = np.load(f)
        for i in range(len(data["reward"])):
            model.replay_buffer.add(
                data["obs"][i][None],
                data["next_obs"][i][None],
                data["action"][i][None],
                np.array([data["reward"][i]]),
                np.array([data["done"][i]]),
                [{}],
                terminations=np.array([data["done"][i]], dtype=bool)
            )
    
    print(f"Added {total_real_steps:,} real-world transitions to replay buffer")
    print(f"Total replay buffer: {model.replay_buffer.size()} steps ({total_real_steps / model.replay_buffer.size()*100:.1f}% real data)")
    
    # Optional: evaluate baseline performance on saved logs
    if a.compare and episode_stats:
        print("\n" + "=" * 70)
        print("Baseline Performance Metrics")
        print("=" * 70)
        total_reward = sum(s["total_reward"] for s in episode_stats)
        avg_latency = np.mean([s["avg_latency"] for s in episode_stats])
        catch_rate = sum(1 for s in episode_stats if s["caught"]) / len(episode_stats) * 100
        
        print(f"  Average latency: {avg_latency:.1f}ms")
        print(f"  Catch rate: {catch_rate:.1f}% ({catch_rate/len(episode_stats)} of {len(episode_stats)} episodes)")
        print(f"  Total reward: {total_reward:+.2f}")
        print("-" * 70)
    
    # Train with combined data
    print(f"\n{'='*70}")
    print("Training Fine-Tuned Policy")
    print("=" * 70)
    print(f"Training updates: {a.updates:,}")
    print(f"Batch size (default): 256")
    
    start_time = time.time()
    model.learn(total_timesteps=a.updates, 
                batch_size=256,
                progress_bar=True)
    
    elapsed = time.time() - start_time
    print(f"\n✓ Training completed in {elapsed:.1f}s")
    
    # Save fine-tuned policy
    model.save(a.out)
    print(f"\n{'='*70}")
    print("Fine-Tuning Complete!")
    print("=" * 70)
    print(f"Saved to: {a.out}.zip")
    print(f"Total real steps used: {total_real_steps:,}")
    print(f"Baseline policy path: {a.policy}")
    
    # Save metadata for tracking
    metadata = {
        "baseline": a.policy,
        "fine_tuned": a.out,
        "real_steps": total_real_steps,
        "updates": a.updates,
        "timestamp": datetime.now().isoformat(),
        "episode_stats": [
            {"file": f.split('/')[-1], **stats} 
            for f, stats in zip(files, episode_stats)
        ] if files else {}
    }
    
    with open(f"{a.out}_metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\nMetadata saved to: {a.out}_metadata.json")
    print("\nNext steps:")
    print("  1. Test on car with improved policy:")
    print(f"     python run_car.py --policy {a.out}.zip")
    print("  2. Collect more real episodes (aim for 5000+ steps)")
    print("  3. Fine-tune again and compare performance")
    print("=" * 70)

if __name__ == "__main__":
    main()