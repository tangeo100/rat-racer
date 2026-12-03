"""Track and compare Rat Racer policy performance over time.

This script aggregates all policy metadata (.json files) and generates
a simple CSV report of training progress.
"""
import glob
import json
import pandas as pd
from datetime import datetime

def load_policy_metadata(pattern="*.zip"):
    """Load all .json metadata files next to policy zip files."""
    policies = {}
    
    # Find all zip policy files and their corresponding metadata
    zip_files = sorted(glob.glob("policy*.zip")) + sorted(glob.glob("*_real.zip"))
    
    for zip_file in zip_files:
        # Look for matching metadata file
        base_name = zip_file.replace(".zip", "")
        metadata_file = f"{base_name}_metadata.json"
        
        if not glob.glob(metadata_file):
            print(f"  ⚠️  No metadata found for {zip_file}")
            continue
        
        with open(metadata_file) as f:
            data = json.load(f)
            policies[base_name] = {
                "name": base_name,
                "timestamp": data.get("timestamp", "N/A"),
                "baseline": data.get("baseline", "N/A"),
                "real_steps": data.get("real_steps", 0),
                "updates": data.get("updates", 0),
                "episode_count": len(data.get("episode_stats", [])),
            }
    
    return policies

def main():
    print("=" * 70)
    print("Rat Racer - Policy Performance Tracker")
    print("=" * 70)
    
    policies = load_policy_metadata()
    
    if not policies:
        print("\nNo policy files found. Train a baseline first:")
        print("  python train_baseline.py --steps 50000 --out baseline_policy")
        return
    
    # Display all loaded policies
    print("\nLoaded Policies:")
    print("-" * 70)
    for name, data in sorted(policies.items()):
        status = "Current (latest)" if "_real" in name or "improved" in name else ""
        print(f"  {name}.zip {status}")
        print(f"    Created: {data['timestamp']}")
        print(f"    Baseline from: {data['baseline']}")
        print(f"    Real steps used: {data['real_steps']:,}")
        print(f"    Episodes collected: {data['episode_count']}")
        print()
    
    # Generate simple CSV report (if pandas available)
    try:
        csv_file = "policy_comparison.csv"
        if policies:
            rows = []
            for name, data in sorted(policies.items()):
                rows.append({
                    "Policy": name,
                    "Created": data["timestamp"] or "",
                    "Baseline": data["baseline"],
                    "Real Steps": data["real_steps"],
                    "Episodes": data["episode_count"],
                })
            
            df = pd.DataFrame(rows)
            df.to_csv(csv_file, index=False)
            print("=" * 70)
            print(f"Saved comparison report to: {csv_file}")
    except ImportError:
        print("\n⚠️  pandas not installed. Install with:")
        print("  pip install pandas")
    
    # Show training suggestions based on current state
    latest = policies.get(list(policies.keys())[-1], {}) if policies else {}
    real_steps = latest.get("real_steps", 0)
    
    print("\n" + "=" * 70)
    print("Training Recommendations")
    print("=" * 70)
    
    if real_steps < 500:
        print(f"  📦 Current: {real_steps:,} real steps collected")
        print(f"  💡 Recommendation: Collect more data before fine-tuning")
        print(f"     - Target: at least 1,000 steps (preferably 5,000+)")
    elif real_steps < 2000:
        print(f"  📦 Current: {real_steps:,} real steps collected")
        print(f"  💡 Recommendation: Good progress! Consider fine-tuning now")
        print(f"     - Fine-tune after ~5,000-10,000 total steps")
    else:
        print(f"  📦 Current: {real_steps:,} real steps collected")
        print(f"  💡 Recommendation: Ready for next fine-tuning iteration!")
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    main()
