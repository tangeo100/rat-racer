#!/usr/bin/env python3
"""
Rat Racer Minimal Dashboard 🐭
================================

Lightest version - just Flask, no charts or fancy features.
Perfect for minimal Raspberry Pi setups.

Usage:
    pip install flask
    python dashboard_minimal.py

Shows basic stats and episode list with simple HTML.
"""

import os
import glob
from datetime import datetime
from flask import Flask

app = Flask(__name__)


def load_episodes():
    """Load episode files."""
    if not os.path.exists("logs"):
        return []
    
    files = sorted(glob.glob("logs/*.npz"))
    return [os.path.basename(f) for f in files]


@app.route("/")
def home():
    """Simple dashboard page."""
    episodes = load_episodes()
    catches = sum(1 for e in episodes if "caught" in e.lower())  # Simple check
    
    html = f"""
    <!DOCTYPE html>
    <html><head><meta charset="UTF-8"><title>Rat Racer Status</title>
    <style>body{{font-family:sans-serif;padding:20px;background:#f5f5f5}}
    .container{{max-width:800px;margin:0 auto;background:white;padding:30px;border-radius:10px;box-shadow:0 2px 8px rgba(0,0,0,0.1)}}
    h1{{color:#667eea;margin-bottom:10px}}header{{background:#667eea;color:white;padding:20px;border-radius:8px;margin-bottom:20px;text-align:center}}</style></head>
    <body><div class="container"><header><h1 style="margin:0;">🐭 Rat Racer Status</h1>
    <p>Episode Count: {len(episodes)}</p></header>

    {% if episodes %}
    <h2 style="border-bottom:2px solid #667eea;padding-bottom:10px;">Episodes:</h2>
    <ul style="list-style:none;padding:0;">
    {% for ep in episodes[-5:] %}<li style="padding:8px;border-bottom:1px solid #eee;">
        {{ ep }}{% if "caught" in ep.lower() %} - CAUGHT{% endif %}</li>{% endfor %}
    </ul>

    <div style="background:#e7f3ff;padding:15px;border-radius:8px;margin-top:20px;">
    <strong>Status:</strong> {{ "🟢 Ready" if episodes else "⚪ No data yet" }}<br>
    <small>Open logs/ to see episode files</small>
    </div>
    {% else %}
    <p style="text-align:center;color:#666;padding:30px;">No episodes collected yet.</p>
    <p style="text-align:center;margin-top:15px;"><strong>Next:</strong> Run <code>python run_car.py --policy policy.zip</code></p>
    {% endif %}

    </div></body></html>"""
    
    return html


@app.route("/check")
def check():
    """Simple status check - just returns episode count."""
    episodes = load_episodes()
    return f"Episodes: {len(episodes)}"


if __name__ == "__main__":
    print("=" * 50)
    print("🐭 Rat Racer Minimal Dashboard")
    print("=" * 50)
    
    episodes = load_episodes()
    if not episodes:
        os.makedirs("logs", exist_ok=True)
        print("Created logs/ directory")
    
    if episodes:
        print(f"Loaded {len(episodes)} episode(s)")
    else:
        print("No episodes yet - run car first")
    
    print("\nStarting server... http://localhost:5000\n")
    app.run(host="0.0.0.0", port=5000, debug=False)
