"""
Rat Racer Post-Training Dashboard (Streamlit) 🐭
=================================================

Modern dashboard to observe model learning after each play session.
Run on Raspberry Pi to monitor progress in real-time.

Usage:
    streamlit run dashboard_streamlit.py

Or simple Python without Streamlit (use dashboard_webapp.py):
    python dashboard_webapp.py

Requirements:
    pip install streamlit pandas numpy matplotlib

Installation on Pi:
    sudo apt update && sudo apt install -y python3-pip
    pip3 install streamlit pandas numpy matplotlib
"""

import os
import glob
import numpy as np
from datetime import datetime
import streamlit as st

# Optional: try to import matplotlib for charts
try:
    import matplotlib
    matplotlib.use('Agg')  # Non-interactive backend
    import matplotlib.pyplot as plt
except ImportError:
    plt = None


def load_episode_data(logs_dir="logs"):
    """Load episode data from .npz files."""
    if not os.path.exists(logs_dir):
        return []
    
    files = sorted(glob.glob(f"{logs_dir}/*.npz"))
    episodes = []
    
    for f in files:
        try:
            data = np.load(f, allow_pickle=True)
            total_reward = float(np.sum(data["reward"])) if "reward" in data else 0
            avg_latency = (float(np.mean(data["latency"])*1000) 
                          if "latency" in data and len(data["latency"]) > 0 else 0)
            caught = bool(np.any(data["done"])) if "done" in data else False
            
            episodes.append({
                "filename": os.path.basename(f),
                "reward": total_reward,
                "latency_ms": avg_latency,
                "caught": caught,
                "timestamp": datetime.fromtimestamp(os.path.getmtime(f)).strftime("%Y-%m-%d %H:%M")
            })
        except Exception:
            episodes.append({
                "filename": os.path.basename(f),
                "reward": 0,
                "latency_ms": 0,
                "caught": False,
                "timestamp": ""
            })
    
    return episodes


def get_milestone(catch_rate):
    """Determine current learning milestone."""
    milestones = {
        "starter": (10, 20),      # 🟢 Starter - scripted behavior
        "learner": (25, 40),      # 🟡 Learner - sim trained
        "advanced": (35, 50),     # 🔵 Advanced - good real-world performance
        "mastery": (50, 100)      # 🟢 Mastery - excellent catch rate
    }
    
    for name, (min_rate, max_rate) in milestones.items():
        if min_rate <= catch_rate < max_rate:
            return name
    
    return "unknown"


def main():
    """Dashboard main function."""
    st.set_page_config(page_title="Rat Racer Learning Dashboard", layout="wide")
    
    # Load data
    episodes = load_episode_data()
    
    if not episodes:
        st.title("🐭 Rat Racer - Learning Dashboard")
        st.markdown("""
        **Welcome!** This dashboard tracks how your AI learns from playing with cats.
        
        **To start collecting data:**
        1. Train baseline: `python train_baseline.py --steps 50000`
        2. Run on car: `python run_car.py --policy policy.zip --explore`
        3. Approve episodes when prompted (type 'y' for valid catches)
        4. Watch metrics improve after fine-tuning!
        
        **Learning stages:**
        | Stage | Catch Rate | Description |
        |-------|------------|-------------|
        | 🟢 Starter | 10-20% | Scripted behavior only |
        | 🟡 Learner | 25-40% | After simulator training |
        | 🔵 Advanced | 35-50% | Good real-world performance |
        | 🟢 Mastery | >50% | Excellent catch rate |
        """)
    else:
        st.title("🐭 Rat Racer - Learning Dashboard")
        
        # Compute stats
        catches = sum(1 for e in episodes if e["caught"])
        catch_rate = catches / len(episodes) * 100
        
        rewards = [e["reward"] for e in episodes if "reward" in e]
        valid_rewards = [r for r in rewards if r and isinstance(r, (int, float)) and r > 0]
        
        latencies = [e.get("latency_ms", 0) for e in episodes]
        
        # Milestone
        milestone = get_milestone(catch_rate)
        milestone_labels = {
            "starter": "🟢 Starter", "learner": "🟡 Learner",
            "advanced": "🔵 Advanced", "mastery": "🟢 Mastery"
        }
        
        # Summary cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Episodes", len(episodes), delta=f"{len(episodes)-catches} failed")
        
        with col2:
            st.metric("Catch Rate", f"{catch_rate:.1f}%", 
                     delta=f"{catches}/{len(episodes)} catches")
        
        with col3:
            st.metric("Avg Survival", f"{round(np.mean(valid_rewards), 1) if valid_rewards else 'N/A'}s",
                     help="Average time survived per episode")
        
        with col4:
            st.metric("Avg Latency", f"{round(np.mean(latencies), 1)}ms" if latencies else "N/A",
                     delta=f"Lower = faster response")
        
        # Milestone badge
        st.markdown(f"""<div style="text-align:center;font-size:24px;margin-top:20px;">
            {milestone_labels.get(milestone, '🔶 Unknown')}
            <br><span style="font-size:14px;color:#666;">Current stage</span>
        </div>""", unsafe_allow_html=True)
        
        # Charts if matplotlib available
        if plt:
            st.markdown("### Performance Trends")
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig, ax = plt.subplots(figsize=(8, 4))
                x = range(len(episodes[-5:]))
                y = [sum(1 for e in episodes[-5-i:] if e["caught"])/max(1,len(episodes[-5-i:]))*100 
                      for i in range(5)]
                
                ax.plot(x, y, marker='o', linewidth=2)
                ax.set_title("Catch Rate (last 5 episodes)")
                ax.set_ylabel("Catch Rate (%)")
                ax.grid(True, alpha=0.3)
                st.pyplot(fig)
            
            with col2:
                fig, ax = plt.subplots(figsize=(8, 4))
                valid_survival = [e["reward"] for e in episodes[-10:] 
                                  if "reward" in e and e["reward"] > 0]
                
                if valid_survival:
                    x = range(len(valid_survival))
                    ax.plot(x, valid_survival, marker='o', linewidth=2)
                    ax.set_title("Survival Time (last 10 episodes)")
                    ax.set_ylabel("Time (seconds)")
                    ax.grid(True, alpha=0.3)
                else:
                    st.pyplot(fig)
        
        # Recent episodes list
        st.markdown("### Recent Episodes")
        
        for ep in reversed(episodes[-5:]):  # Last 5 episodes
            with st.container():
                status = "✅" if ep["caught"] else "⏱️"
                st.write(f"**{status}** {ep['filename']}: {ep['reward']:+.1f}s survival, {ep.get('latency_ms',0):.1f}ms")
                
        # Recommendations
        st.markdown("---")
        st.markdown("### 💡 Training Tips")
        
        if catch_rate < 25:
            st.info("🟢 **Starter**: Continue collecting episodes. Aim for 1,000+ total steps.")
        elif catch_rate < 35:
            st.success("🟡 **Learner**: Good progress! Fine-tune after ~1,000 real steps.")
        elif catch_rate < 50:
            st.balloons("🔵 **Advanced**: Excellent performance! Consider fine-tuning now.")
        else:
            st.info("🟢 **Mastery**: Outstanding! Experiment with varied environments.")
        
        st.info("""
        **Next steps:**
        1. Run more episodes: `python run_car.py --policy <policy>`
        2. Copy logs to laptop
        3. Fine-tune: `python finetune.py --policy ... --logs-dir logs`
        4. Upload new policy back to Pi
        
        **View on Pi**: Open browser at localhost:8501
        """)


if __name__ == "__main__":
    main()
