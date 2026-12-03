#!/usr/bin/env python3
"""
Rat Racer Simple Web Dashboard 🐭
==================================

Lightweight Flask-based dashboard that works on Raspberry Pi.
No heavy dependencies - just Flask, numpy, and standard library.

Usage:
    pip install flask numpy pandas matplotlib
    python dashboard_webapp.py
    
Or use minimal version (no charts):
    pip install flask
    python dashboard_webapp_minimal.py
"""

import os
import glob
import json
from datetime import datetime
from flask import Flask, render_template_string, jsonify

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

app = Flask(__name__)


def load_episodes():
    """Load episode data from logs directory."""
    if not os.path.exists("logs"):
        return []
    
    files = sorted(glob.glob("logs/*.npz"))
    episodes = []
    
    for f in files:
        try:
            if HAS_NUMPY:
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
                    "caught": caught,
                    "timestamp": datetime.fromtimestamp(os.path.getmtime(f)).strftime("%Y-%m-%d %H:%M")
                })
            else:
                episodes.append({
                    "filename": os.path.basename(f),
                    "reward": 0,
                    "latency_ms": 0,
                    "caught": False,
                    "timestamp": ""
                })
        except Exception as e:
            print(f"Warning: Could not load {f}: {e}")
            episodes.append({
                "filename": os.path.basename(f),
                "reward": 0,
                "latency_ms": 0,
                "caught": False,
                "timestamp": ""
            })
    
    return episodes


def compute_stats(episodes):
    """Compute aggregate statistics."""
    if not episodes:
        return {
            "total": 0,
            "catches": 0,
            "failed": 0,
            "catch_rate": 0,
            "avg_survival": 0,
            "avg_latency": 0
        }
    
    catches = sum(1 for e in episodes if e.get("caught", False))
    rewards = [e["reward"] for e in episodes if HAS_NUMPY and e.get("reward", 0) > 0]
    latencies = [e.get("latency_ms", 0) for e in episodes]
    
    return {
        "total": len(episodes),
        "catches": catches,
        "failed": len(episodes) - catches,
        "catch_rate": round(catches / len(episodes) * 100, 2) if episodes else 0,
        "avg_survival": round(np.mean(rewards), 2) if rewards and HAS_NUMPY else 0,
        "avg_latency": round(np.mean(latencies), 2) if latencies else 0
    }


def get_milestone(catch_rate):
    """Get current learning milestone."""
    milestones = [
        ("🟢 Starter", 10, 20),
        ("🟡 Learner", 25, 40),
        ("🔵 Advanced", 35, 50),
        ("🟢 Mastery", 50, 100)
    ]
    
    for label, min_rate, max_rate in milestones:
        if min_rate <= catch_rate < max_rate:
            return label
    
    return "Starter"


DASHBOARD_HTML = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Rat Racer - Learning Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f8f9fa; color: #333; line-height: 1.6; }
        .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
        
        header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 0 0 20px 20px; margin-bottom: 20px; text-align: center; }
        header h1 { font-size: 2.2em; margin-bottom: 8px; }
        
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 15px; margin-bottom: 25px; }
        .card { background: white; padding: 20px; border-radius: 15px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); text-align: center; transition: transform 0.2s; }
        .card:hover { transform: translateY(-3px); }
        .card h3 { color: #666; font-size: 0.85em; margin-bottom: 8px; text-transform: uppercase; letter-spacing: 0.5px; }
        .card .value { font-size: 2.2em; font-weight: bold; color: #333; }
        .card .label { color: #888; font-size: 0.8em; margin-top: 4px; }
        
        .milestone-box { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 15px; text-align: center; margin-bottom: 25px; }
        .milestone-icon { font-size: 2.5em; display: block; margin-bottom: 8px; }
        
        .progress-container { background: white; padding: 20px; border-radius: 15px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin-bottom: 25px; }
        .progress-header { display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 0.9em; }
        .progress-bar { height: 28px; background: #e9ecef; border-radius: 14px; overflow: hidden; position: relative; }
        .progress-fill { height: 100%; transition: width 0.5s ease; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; }
        
        .episodes-section h2, .tips-section h2 { border-bottom: 2px solid #667eea; padding-bottom: 10px; margin-bottom: 15px; color: #333; }
        
        .episodes-list { background: white; border-radius: 15px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
        .episode-item { padding: 15px 20px; border-bottom: 1px solid #f1f1f1; display: flex; justify-content: space-between; align-items: center; transition: background 0.2s; }
        .episode-item:last-child { border-bottom: none; }
        .episode-item:hover { background: #f8f9fa; }
        .episode-name { font-weight: 500; }
        .episode-info { color: #666; font-size: 0.85em; margin-top: 4px; }
        
        .status-badge { padding: 6px 14px; border-radius: 20px; font-size: 0.85em; font-weight: 600; text-transform: uppercase; }
        .status-catch { background: #d4edda; color: #155724; }
        .status-fail { background: #e9ecef; color: #6c757d; }
        
        .tips-box { background: white; padding: 20px; border-radius: 15px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin-top: 20px; }
        .tip-item { padding: 12px; background: #f8f9fa; border-left: 4px solid #667eea; margin-bottom: 10px; border-radius: 0 8px 8px 0; }
        
        footer { text-align: center; padding: 30px; color: #666; font-size: 0.9em; }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🐭 Rat Racer - Learning Dashboard</h1>
            <p>Monitor your AI's progress catching cats after each play session</p>
        </header>

        {% if episodes %}
        <!-- Stats Cards -->
        <div class="stats-grid">
            <div class="card">
                <h3>Total Episodes</h3>
                <div class="value">{{ stats.total }}</div>
                <div class="label">Episodes collected</div>
            </div>
            
            <div class="card">
                <h3>Catch Rate</h3>
                <div class="value">{{ stats.catch_rate }}%</div>
                <div class="label">{{ stats.catches }} / {{ stats.total }} catches</div>
            </div>
            
            <div class="card">
                <h3>Avg Survival</h3>
                <div class="value">{{ "%.1f"|format(stats.avg_survival) }}s</div>
                <div class="label">Time survived per episode</div>
            </div>
            
            <div class="card">
                <h3>Avg Latency</h3>
                <div class="value">{{ "%.1f"|format(stats.avg_latency) }}ms</div>
                <div class="label">Response time (lower is better)</div>
            </div>
        </div>

        <!-- Milestone -->
        <div class="milestone-box">
            <span class="milestone-icon">{{ milestone }}</span>
            <strong>Current Stage: {{ stats.catch_rate }}% catch rate</strong>
        </div>

        <!-- Progress Bar -->
        <div class="progress-container">
            <div class="progress-header">
                <span><strong>{{ stats.catch_rate }}%</strong> Catch Rate Progress</span>
                <span>Target: >50% for good performance</span>
            </div>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {{ "%.1f"|format(stats.catch_rate) }}%; background: linear-gradient(90deg, #667eea, #764ba2);">
                    {{ "%.1f"|format(stats.catch_rate) }}%
                </div>
            </div>
        </div>

        <!-- Recent Episodes -->
        <section class="episodes-section">
            <h2>Recent Play Sessions</h2>
            {% set all_episodes = episodes[-10:] %}
            
            {% for ep in reversed(all_episodes) %}
            <div class="episode-item">
                <div>
                    <div class="episode-name">{{ ep.filename }}</div>
                    <div class="episode-info">{{ ep.timestamp }} | {{ "%.1f"|format(ep.reward) if ep.reward else 'N/A' }}s survival 
                        {% if ep.latency_ms != 0 %}| {{ "%.1f"|format(ep.latency_ms) }}ms latency{% endif %}
                    </div>
                </div>
                <div class="status-badge {% if ep.caught %}status-catch{% else %}status-fail{% endif %}">
                    {% if ep.caught %}🎯 CAUGHT{% else %}⏱️ {{ "%.0f"|format(ep.reward) }}s survival{% endif %}
                </div>
            </div>
            {% endfor %}
        </section>

        <!-- Training Tips -->
        <section class="tips-section">
            <h2>🎯 Training Recommendations</h2>
            
            {% set current_milestone = get_milestone(stats.catch_rate) %}
            {% set milestone_info = {
                'Starter': {'title': '🟢 Starter Stage', 'text': 'Your model is learning the basics. Continue collecting episodes and fine-tune after ~1,000 real steps.', 'color': '#e8f4fd'},
                'Learner': {'title': '🟡 Learner Stage', 'text': 'Good progress from simulator training! Fine-tune after ~1,000-2,000 real steps to improve performance.', 'color': '#fff3cd'},
                'Advanced': {'title': '🔵 Advanced Stage', 'text': 'Excellent performance on real hardware. Consider fine-tuning now and collect more varied data.', 'color': '#cce5ff'},
                'Mastery': {'title': '🟢 Mastery Stage', 'text': 'Outstanding! Your car catches cats reliably. Experiment with higher speeds or challenging environments.', 'color': '#d4edda'}
            }.get(current_milestone, {'title': '🔶 Unknown', 'text': 'Continue collecting data and fine-tuning as needed.'}) %}

            <div style="background: {{ milestone_info.color }}; padding: 20px; border-radius: 10px; margin-bottom: 15px;">
                <h3 style="margin: 0 0 8px 0;">{{ milestone_info.title }}</h3>
                <p>{{ milestone_info.text }}</p>
            </div>

            <div class="tip-item">
                <strong>Current Progress:</strong> {{ stats.catch_rate }}% catch rate ({{ stats.catches }} successful catches out of {{ stats.total }} episodes)
            </div>
            
            <div class="tip-item">
                <strong>Next Steps:</strong> 
                1. Run more episodes: <code>python run_car.py --policy policy.zip</code><br>
                2. Approve valid catches when prompted<br>
                3. Copy logs to laptop and fine-tune:<br>
                   &nbsp;&nbsp;<code>python finetune.py --policy baseline_policy.zip --logs-dir logs --updates 1500</code><br>
                4. Upload new policy back to Pi
            </div>

            <div class="tip-item">
                <strong>View on Pi:</strong> Open browser at <a href="http://localhost:5000" style="color: #667eea;">http://localhost:5000</a><br>
                <strong>To monitor continuously:</strong> Consider setting up a cron job or system monitor for auto-refresh
            </div>
        </section>

        {% else %}
        <!-- No episodes yet -->
        <div style="background: white; padding: 40px; border-radius: 15px; text-align: center; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
            <h2>🚀 Welcome to Rat Racer Dashboard!</h2>
            <p style="color: #666; margin: 20px 0;">This dashboard tracks your AI's learning progress as it plays with your cats.</p>
            
            <div style="text-align: left; background: #f8f9fa; padding: 25px; border-radius: 10px; max-width: 600px; margin: 0 auto;">
                <h3 style="margin-bottom: 15px;">📋 What you need to do:</h3>
                <ol style="margin-left: 20px;">
                    <li><strong>Train baseline:</strong> Run <code>python train_baseline.py --steps 50000</code></li>
                    <li><strong>Deploy to Pi:</strong> Upload policy and run <code>python run_car.py --policy policy.zip --explore</code></li>
                    <li><strong>Collect episodes:</strong> Play with your cats, approve valid catches when prompted</li>
                    <li><strong>Watch metrics improve:</strong> Fine-tune every ~1,000 real steps for better performance</li>
                </ol>

                <h3 style="margin: 25px 0 15px;">📊 Expected Progression:</h3>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr style="border-bottom: 1px solid #dee2e6;">
                        <td style="padding: 8px; text-align: left;"><strong>🟢 Starter</strong></td>
                        <td style="padding: 8px; text-align: left;">10-20% catch rate (scripted behavior)</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #dee2e6;">
                        <td style="padding: 8px; text-align: left;"><strong>🟡 Learner</strong></td>
                        <td style="padding: 8px; text-align: left;">25-40% catch rate (simulator trained)</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #dee2e6;">
                        <td style="padding: 8px; text-align: left;"><strong>🔵 Advanced</strong></td>
                        <td style="padding: 8px; text-align: left;">35-50% catch rate (good real-world performance)</td>
                    </tr>
                    <tr>
                        <td style="padding: 8px; text-align: left;"><strong>🟢 Mastery</strong></td>
                        <td style="padding: 8px; text-align: left;">>50% catch rate (excellent)</td>
                    </tr>
                </table>
            </div>

            <p style="margin-top: 25px; color: #667eea;"><strong>Tip:</strong> This dashboard automatically updates when you refresh the page after collecting new episodes.</p>
        </div>
        {% endif %}

        <footer>
            <p><strong>Rat Racer Dashboard</strong> • Monitoring AI learning progress for your cat-catching robot</p>
            <p style="font-size: 0.8em; color: #999; margin-top: 10px;">
                Episodes collected from logs/ directory | Refresh page to see latest data<br>
                Part of the Rat Racer project • Catch cats with machine learning! 🐭🐱
            </p>
        </footer>
    </div>
</body>
</html>
'''


@app.route("/")
def dashboard():
    """Render main dashboard."""
    episodes = load_episodes()
    stats = compute_stats(episodes) if episodes else None
    
    # Determine milestone
    if stats:
        milestone = get_milestone(stats["catch_rate"])
    elif not episodes:
        milestone = "🚀 New"
    else:
        milestone = "🔶 Unknown"
    
    return render_template_string(DASHBOARD_HTML, episodes=episodes, stats=stats, milestone=milestone)


@app.route("/api/stats")
def api_stats():
    """API endpoint for programmatic access."""
    episodes = load_episodes()
    stats = compute_stats(episodes) if episodes else {}
    
    return jsonify({
        "episodes": len(episodes),
        "catch_rate": stats.get("catch_rate", 0),
        "catches": stats.get("catches", 0),
        "avg_survival": stats.get("avg_survival", 0),
        "avg_latency": stats.get("avg_latency", 0)
    })


if __name__ == "__main__":
    print("=" * 65)
    print("🐭 Rat Racer Post-Training Dashboard".center(65))
    print("=" * 65)
    
    # Check if logs exist
    logs_dir = "logs"
    if not os.path.exists(logs_dir):
        os.makedirs(logs_dir)
        print(f"\n✅ Created {logs_dir}/ directory for episode data")
    
    episodes = load_episodes()
    
    if not episodes:
        print("\n⚠️  No episode data found in logs/")
        print("   Run: python run_car.py --policy <your_policy>")
        print("   Then approve episodes to generate logs/*.npz files")
    else:
        stats = compute_stats(episodes)
        catches = sum(1 for e in episodes if e.get("caught", False))
        
        print(f"\n✅ Loaded {len(episodes)} episode(s) from {logs_dir}/")
        print(f"   Successful catches: {catches}/{len(episodes)}")
        print(f"   Catch rate: {catches/len(episodes)*100:.1f}%")
    
    print("\n🚀 Starting dashboard server...")
    print("📱 Open your browser and go to: http://localhost:5000")
    print("=" * 65)
    
    # Run Flask on all interfaces for Pi network access
    app.run(host="0.0.0.0", port=5000, debug=False)
