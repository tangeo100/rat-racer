"""
Rat Racer Post-Training Dashboard 🐭
=====================================

Shows how much the model has learned after each play session.
Run on Raspberry Pi to monitor progress in real-time.

Usage:
    python dashboard.py

Features:
- Real-time learning metrics from episode logs
- Catch rate and performance trends over time  
- Simple web interface (Flask-based, minimal dependencies)
- Works on Raspberry Pi with basic packages
"""

import json
import glob
import os
from datetime import datetime
from flask import Flask, render_template_string, jsonify

app = Flask(__name__)


def load_episode_data(logs_dir="logs"):
    """Load all episode statistics from .npz log files."""
    data_files = sorted(glob.glob(os.path.join(logs_dir, "*.npz")))
    episodes = []
    
    for filepath in data_files:
        # For now, we'll parse metadata or basic stats
        # Full npz parsing would need numpy loaded on Pi
        basename = os.path.basename(filepath)
        
        try:
            import numpy as np
            data = np.load(filepath, allow_pickle=True)
            
            total_reward = float(np.sum(data["reward"])) if "reward" in data else None
            avg_latency = float(np.mean(data["latency"])*1000) if "latency" in data and len(data["latency"]) > 0 else None
            caught = bool(np.any(data["done"])) if "done" in data else False
            
            episodes.append({
                "filename": basename,
                "total_reward": total_reward or 0,
                "avg_latency_ms": avg_latency or 0,
                "caught": caught,
                "timestamp": datetime.fromtimestamp(
                    os.path.getmtime(filepath)
                ).isoformat()
            })
        except Exception:
            # Fallback if numpy not available or file corrupt
            episodes.append({
                "filename": basename,
                "total_reward": 0,
                "avg_latency_ms": 0,
                "caught": False,
                "timestamp": ""
            })
    
    return episodes


@app.route("/")
def dashboard():
    """Render the main dashboard."""
    episodes = load_episode_data()
    stats = compute_stats(episodes)
    
    return render_template(
        template_name="dashboard.html",
        title="Rat Racer - Learning Dashboard",
        episode_count=len(episodes),
        total_episodes=stats["total_episodes"],
        catch_rate=stats["catch_rate"],
        avg_survival=stats["avg_survival"],
        avg_latency=stats["avg_latency"],
        episodes=episodes,
        latest_episode=episodes[-1] if episodes else None,
    )


@app.route("/api/stats")
def api_stats():
    """API endpoint for statistics."""
    episodes = load_episode_data()
    return jsonify({
        "episode_count": len(episodes),
        "catch_rate": round(compute_stats(episodes)["catch_rate"], 2),
        "avg_survival": round(compute_stats(epies["avg_survival"]), 2),
        "avg_latency_ms": round(compute_stats(episodes)["avg_latency"], 2)
    })


def compute_stats(episodes):
    """Compute aggregate statistics."""
    if not episodes:
        return {
            "total_episodes": 0,
            "catch_rate": 0,
            "avg_survival": 0,
            "avg_latency": 0,
            "catches": 0,
            "failed": 0,
        }
    
    total = len(episodes)
    catches = sum(1 for e in episodes if e["caught"])
    
    return {
        "total_episodes": total,
        "catch_rate": (catches / total * 100) if total > 0 else 0,
        "avg_survival": round(np.mean([e["total_reward"] for e in episodes]), 2) if any("reward" in e for e in episodes) and episodes else 0,
        "avg_latency": round(np.mean([e["avg_latency_ms"] for e in episodes]), 2) if episodes else 0,
    }


# HTML template for dashboard
DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} - Cat Catcher Progress</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f5f5f5; color: #333; }}
        .container {{ max-width: 1200px; margin: 0 auto; padding: 20px; }}
        
        header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px 20px; border-radius: 0 0 20px 20px; margin-bottom: 20px; }}
        header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        header p {{ opacity: 0.9; font-size: 1.1em; }}
        
        .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }}
        .stat-card {{ background: white; padding: 25px; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); text-align: center; }}
        .stat-card h3 {{ color: #666; font-size: 0.9em; margin-bottom: 10px; }}
        .stat-value {{ font-size: 2.5em; font-weight: bold; color: #333; }}
        .stat-label {{ color: #888; font-size: 0.85em; margin-top: 5px; }}
        
        .progress-bar-container {{ background: white; padding: 25px; border-radius: 15px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); margin-bottom: 30px; }}
        .progress-labels {{ display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 0.9em; }}
        .progress-track {{ height: 30px; background: #e0e0e0; border-radius: 15px; overflow: hidden; position: relative; }}
        .progress-fill {{ height: 100%; transition: width 0.5s ease; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; }}
        
        .episodes-list {{ background: white; border-radius: 15px; overflow: hidden; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }}
        .episode-item {{ padding: 20px; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; align-items: center; }}
        .episode-item:last-child {{ border-bottom: none; }}
        .episode-info h4 {{ margin-bottom: 5px; }}
        .episode-meta {{ font-size: 0.85em; color: #666; }}
        .episode-status {{ padding: 8px 15px; border-radius: 20px; font-size: 0.85em; font-weight: bold; }}
        .status-catch {{ background: #d4edda; color: #155724; }}
        .status-fail {{ background: #f8d7da; color: #721c24; }}
        
        .learning-indicator {{ background: white; padding: 20px; border-radius: 15px; margin-top: 30px; text-align: center; }}
        .indicators-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 15px; margin-top: 20px; }}
        .indicator {{ padding: 15px; border-radius: 10px; text-align: center; }}
        
        footer {{ text-align: center; padding: 30px; color: #666; font-size: 0.9em; }}
        
        @media (max-width: 768px) {{
            .stats-grid {{ grid-template-columns: repeat(2, 1fr); }}
            header h1 {{ font-size: 1.8em; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🐭 Rat Racer - Learning Dashboard</h1>
            <p>Monitor how your AI learns to catch cats after each play session</p>
        </header>

        <!-- Main Statistics -->
        <div class="stats-grid">
            <div class="stat-card">
                <h3>Total Episodes</h3>
                <div class="stat-value">{total_episodes:,}</div>
                <div class="stat-label">Episodes collected</div>
            </div>
            
            <div class="stat-card">
                <h3>Catch Rate</h3>
                <div class="stat-value">{catch_rate:.1f}%</div>
                <div class="stat-label">Successful catches / {total_episodes} episodes</div>
            </div>
            
            <div class="stat-card">
                <h3>Avg. Survival Time</h3>
                <div class="stat-value">{avg_survival:.1f}s</div>
                <div class="stat-label">How long car survives per episode</div>
            </div>
            
            <div class="stat-card">
                <h3>Avg. Latency</h3>
                <div class="stat-value">{avg_latency:.1f}ms</div>
                <div class="stat-label">Response time per control step</div>
            </div>
        </div>

        <!-- Progress Bar -->
        <div class="progress-bar-container">
            <div class="progress-labels">
                <span><strong>{catch_rate:.1f}%</strong> Catch Rate Progress</span>
                <span>Target: >50% for good performance</span>
            </div>
            <div class="progress-track">
                <div class="progress-fill" style="width: min({catch_rate}, 100)%; background: linear-gradient(90deg, #667eea, #764ba2);">
                    {catch_rate:.1f}%
                </div>
            </div>
        </div>

        <!-- Recent Episodes -->
        <h2 style="margin: 30px 0 15px;">Recent Play Sessions</h2>
        <div class="episodes-list">
            {episodes_html}
        </div>

        <!-- Learning Milestones -->
        <div class="learning-indicator">
            <h3 style="margin-bottom: 15px;">🎯 Learning Progression Milestones</h3>
            <div class="indicators-grid">
                <div class="indicator" style="background: #e8f4fd; color: #0c5460;">
                    <strong>Starter 🟢</strong><br>
                    10-20% catch rate<br>
                    Scripted behavior only
                </div>
                <div class="indicator" style="background: #fff3cd; color: #856404;">
                    <strong>Learner 🟡</strong><br>
                    25-40% catch rate<br>
                    After simulator training
                </div>
                <div class="indicator" style="background: #cce5ff; color: #004085;">
                    <strong>Advanced 🔵</strong><br>
                    35-50% catch rate<br>
                    After ~1,000 real steps
                </div>
                <div class="indicator" style="background: #d4edda; color: #155724;">
                    <strong>Mastery 🟢</strong><br>
                    >50% catch rate<br>
                    After 5,000+ real steps
                </div>
            </div>
        </div>

        <footer>
            <p>Rat Racer Dashboard • Monitoring AI learning progress for your cat-catching robot</p>
            <p style="font-size: 0.8em; margin-top: 10px;">Episodes collected from logs/ directory | Press Ctrl+R to refresh data</p>
        </footer>
    </div>
</body>
</html>
"""


def get_episodes_html(episodes):
    """Generate HTML for episodes list."""
    html_parts = []
    for ep in episodes[-10:]:  # Last 10 episodes
        status_class = "status-catch" if ep["caught"] else "status-fail"
        status_text = "🎯 CAUGHT" if ep["caught"] else f"⏱️ {ep['total_reward']:+.0f}s survival"
        
        html_parts.append(f"""
            <div class="episode-item">
                <div class="episode-info">
                    <h4>{ep['filename']}</h4>
                    <div class="episode-meta">
                        {ep['timestamp']} | {ep['total_reward'] or 0:+.1f}s survival
                        {'' if ep['avg_latency_ms'] == 0 else f' | {ep["avg_latency_ms"]:.0f}ms latency'}
                    </div>
                </div>
                <div class="episode-status {status_class}">{status_text}</div>
            </div>
        """)
    
    return "\\n".join(html_parts)


if __name__ == "__main__":
    print("=" * 60)
    print("Rat Racer Post-Training Dashboard 🐭")
    print("=" * 60)
    
    # Check if logs directory exists
    logs_dir = "logs"
    if not os.path.exists(logs_dir):
        os.makedirs(logs_dir)
        print(f"\nCreated {logs_dir}/ directory for episode data")
    
    episodes = load_episode_data()
    
    if not episodes:
        print("\n⚠️  No episode data found yet.")
        print("   Run: python run_car.py --policy <your_policy>")
        print("   Then approve episodes to generate logs/*.npz files")
    else:
        total = len(episodes)
        catches = sum(1 for e in episodes if e["caught"])
        
        print(f"\n✅ Loaded {total} episode(s) from {logs_dir}/")
        print(f"   Successful catches: {catches}/{total}")
        print(f"   Catch rate: {catches/total*100:.1f}%")
    
    print("\nStarting dashboard server...")
    print("Open your browser and go to: http://localhost:5000")
    print("=" * 60)
    
    # Run on localhost for Pi
    app.run(host="0.0.0.0", port=5000, debug=False)
