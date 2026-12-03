#!/usr/bin/env python3
"""
Rat Racer Training Monitor 🐭
=============================

Automatically tracks learning progress and saves status updates.
Can run as a background service on Pi to show continuous monitoring.

Usage:
    # Manual check every 5 minutes
    while true; do sleep 300 && python train_monitor.py; done
    
    # Or as cron job (edit /etc/crontab or user crontab)
    0 */5 * * * /usr/bin/python3 /path/to/training/train_monitor.py >> /path/to/logs/training.log 2>&1

Features:
- Updates status file after each play session
- Logs progress to training log
- Can be configured to auto-fine-tune when threshold reached
"""

import os
import glob
import json
from datetime import datetime


def load_episodes(logs_dir="logs"):
    """Load episode data."""
    if not os.path.exists(logs_dir):
        return []
    
    files = sorted(glob.glob(f"{logs_dir}/*.npz"))
    
    try:
        import numpy as np
        episodes = []
        
        for f in files:
            data = np.load(f, allow_pickle=True)
            
            reward = float(np.sum(data["reward"])) if "reward" in data else 0
            
            latency_data = data.get("latency", [])
            avg_latency = (float(np.mean(latency_data)) * 1000 
                          if len(latency_data) > 0 else 0)
            
            done_data = data.get("done", [])
            caught = bool(any(done_data)) if "done" in data else False
            
            episodes.append({
                "filename": os.path.basename(f),
                "reward": reward,
                "latency_ms": avg_latency,
                "caught": caught
            })
        
        return episodes
    except Exception as e:
        print(f"Warning: Could not load episode data: {e}")
        return []


def compute_stats(episodes):
    """Compute aggregate statistics."""
    if not episodes:
        return None
    
    catches = sum(1 for e in episodes if e.get("caught", False))
    rewards = [e["reward"] for e in episodes if e.get("reward", 0) > 0]
    latencies = [e.get("latency_ms", 0) for e in episodes]
    
    return {
        "total": len(episodes),
        "catches": catches,
        "catch_rate": catches / len(episodes) * 100,
        "avg_survival": sum(rewards) / len(rewards) if rewards else 0,
        "avg_latency_ms": sum(latencies) / len(latencies) if latencies else 0,
    }


def get_milestone(catch_rate):
    """Get current learning milestone."""
    milestones = [
        ("Starter", "🟢", 10, 20),
        ("Learner", "🟡", 25, 40),
        ("Advanced", "🔵", 35, 50),
        ("Mastery", "🟢", 50, 100)
    ]
    
    for name, icon, min_rate, max_rate in milestones:
        if min_rate <= catch_rate < max_rate:
            return name, icon
    
    return "Unknown", "🔶"


def save_status(logs_dir="logs", status_file=".training_status.json"):
    """Save current training status to file."""
    episodes = load_episodes(logs_dir)
    stats = compute_stats(episodes) if episodes else None
    timestamp = datetime.now().isoformat()
    
    if not stats:
        status = {
            "timestamp": timestamp,
            "status": "no_data",
            "total_episodes": 0,
            "catch_rate": 0,
            "catches": 0,
            "stage": "No episodes yet. Run car first."
        }
    else:
        catches = stats["catches"]
        catch_rate = stats["catch_rate"]
        stage_name, stage_icon = get_milestone(catch_rate)
        
        status = {
            "timestamp": timestamp,
            "status": "training",
            "total_episodes": stats["total"],
            "catch_rate": round(catch_rate, 2),
            "catches": catches,
            "avg_survival": round(stats["avg_survival"], 2) if isinstance(stats["avg_survival"], (int, float)) else None,
            "avg_latency_ms": round(stats["avg_latency_ms"], 2) if isinstance(stats["avg_latency_ms"], (int, float)) else None,
            "stage": stage_name,
            "icon": stage_icon
        }
    
    # Save status file
    status_path = os.path.join(logs_dir or ".", status_file)
    try:
        with open(status_path, "w") as f:
            json.dump(status, f, indent=2)
        return True, status
    except Exception as e:
        print(f"Error saving status: {e}")
        return False, None


def print_status(episodes):
    """Print status summary to console."""
    import numpy as np
    
    if not episodes:
        print("No episode data yet.")
        print("To start collecting data:")
        print("  python run_car.py --policy <policy> --explore")
        return
    
    stats = compute_stats(episodes)
    catches = stats["catches"]
    catch_rate = stats["catch_rate"]
    stage_name, stage_icon = get_milestone(catch_rate)
    
    print("=" * 60)
    print(f"🐭 Rat Racer Training Monitor".center(60))
    print("=" * 60)
    print(f"\nEpisodes: {len(episodes):,}")
    print(f"Catches: {catches}/{len(episodes):,} ({catch_rate:.1f}%)")
    print(f"\n{stage_icon} Current Stage: {stage_name}")
    print(f"📊 Progress Bar: [{'█' * int(catch_rate/10)}][{'░' * (10 - int(catch_rate/10))}] {catch_rate:.0f}%")
    
    avg_survival = stats.get("avg_survival")
    if isinstance(avg_survival, (int, float)):
        print(f"⏱️  Avg Survival: {avg_survival:.1f}s")
    
    avg_latency = stats.get("avg_latency_ms")
    if isinstance(avg_latency, (int, float)):
        print(f"⚡ Avg Latency: {avg_latency:.1f}ms")


def main():
    """Main entry point."""
    logs_dir = os.environ.get("LOGS_DIR", "logs")
    
    episodes = load_episodes(logs_dir)
    
    if save_status(logs_dir):
        print("\n✅ Status saved to: training_status.json")
    
    print_status(episodes)
    
    return len(episodes), sum(1 for e in episodes if e.get("caught", False))


if __name__ == "__main__":
    total, catches = main()
    
    if total == 0:
        print("\n💡 Tip: Run car first to collect episodes:")
        print(f"   python run_car.py --policy <your_policy>")
