#!/usr/bin/env python3
"""
Rat Racer Quick Status Check 🐭
================================

Check learning progress without starting the full dashboard.
Shows current catch rate, episodes collected, and milestone.

Usage:
    python check_status.py

Or add to crontab for scheduled updates:
    0 * * * * /path/to/python check_status.py >> /path/to/status.log 2>&1
"""

import os
import glob
from datetime import datetime


def load_episode_count(logs_dir="logs"):
    """Count episodes from .npz files."""
    if not os.path.exists(logs_dir):
        return 0
    
    return len(glob.glob(f"{logs_dir}/*.npz"))


def load_basic_stats(logs_dir="logs"):
    """Load basic statistics."""
    import numpy as np
    
    if not os.path.exists(logs_dir):
        return None
    
    files = glob.glob(f"{logs_dir}/*.npz")
    
    if not files:
        return None
    
    catches = 0
    total_rewards = []
    latencies = []
    
    for f in sorted(files):
        try:
            data = np.load(f, allow_pickle=True)
            
            if "reward" in data and len(data["reward"]) > 0:
                reward = float(np.sum(data["reward"]))
                total_rewards.append(reward)
            
            if "done" in data and len(data["done"]) > 0:
                # Simple check: any episode ending with caught=True counts as catch
                if np.any(data["done"]):
                    catches += 1
            
            if "latency" in data and len(data["latency"]) > 0:
                latencies.append(float(np.mean(data["latency"])) * 1000)
                
        except Exception as e:
            pass
    
    return {
        "total_episodes": len(files),
        "catches": catches,
        "catch_rate": catches / len(files) * 100 if files else 0,
        "avg_survival": round(np.mean(total_rewards), 2) if total_rewards else None,
        "avg_latency_ms": round(np.mean(latencies), 2) if latencies else None
    }


def get_milestone(catch_rate):
    """Get current learning stage."""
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


def main():
    """Print status summary."""
    print("=" * 60)
    print("🐭 Rat Racer - Quick Status Check".center(60))
    print("=" * 60)
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"Checked at: {timestamp}\n")
    
    # Load stats
    import numpy as np
    
    if not os.path.exists("logs"):
        print("⚠️  No logs directory found. Run car first to collect episodes.\n")
        print("=" * 60)
        return
    
    episode_count = len(glob.glob("logs/*.npz"))
    
    if episode_count == 0:
        stats = None
    else:
        try:
            stats = load_basic_stats()
        except Exception as e:
            print(f"⚠️  Error loading stats: {e}")
            stats = None
    
    if not stats:
        print("No episode data available yet.")
        print("\nTo start collecting data:")
        print("  1. Train baseline: python train_baseline.py --steps 50000")
        print("  2. Run car: python run_car.py --policy policy.zip --explore")
        print("  3. Approve episodes when prompted")
        print("=" * 60)
        return
    
    # Display stats
    catches = stats.get("catches", 0)
    catch_rate = stats.get("catch_rate", 0)
    avg_survival = stats.get("avg_survival")
    avg_latency = stats.get("avg_latency_ms")
    
    milestone_name, milestone_icon = get_milestone(catch_rate)
    
    print(f"📊 Episodes collected: {episode_count:,}")
    print(f"✅ Successful catches: {catches} / {episode_count:,}")
    print(f"🎯 Catch rate: {catch_rate:.1f}%")
    print(f"\n🏆 Current Stage: {milestone_icon} {milestone_name}")
    
    if avg_survival is not None:
        print(f"⏱️  Avg survival time: {avg_survival:.1f}s")
    
    if avg_latency is not None:
        print(f"⚡ Avg latency: {avg_latency:.1f}ms (lower is better)")
    
    # Training recommendations
    print("\n💡 Recommendations:")
    
    if catch_rate < 25:
        print("   🟢 Starter stage: Continue collecting episodes, fine-tune at ~1000 steps")
    elif catch_rate < 35:
        print("   🟡 Learner stage: Good progress! Fine-tune after ~1000-2000 real steps")
    elif catch_rate < 50:
        print("   🔵 Advanced stage: Excellent performance. Consider next iteration.")
    else:
        print("   🟢 Mastery stage: Outstanding! Your AI is catching cats reliably.")
    
    print("\n📁 To view full dashboard:")
    print(f"   Streamlit: streamlit run ../dashboard/dashboard_streamlit.py (port 8501)")
    print(f"   Flask:      python ../dashboard/dashboard_webapp.py (port 5000)")
    
    print("=" * 60)


if __name__ == "__main__":
    main()
