# 🐭 Rat Racer Post-Training Dashboard Guide

Monitor how your AI learns from playing with cats! This dashboard shows progress after each play session.

---

## 📋 Quick Start

### On Raspberry Pi:

```bash
# Install dependencies
pip install flask numpy pandas matplotlib streamlit

# Choose one of these dashboards:

# Option 1: Full Streamlit (beautiful charts, recommended)
streamlit run dashboard_streamlit.py

# Option 2: Flask Web App (good balance of features vs. size)
python dashboard_webapp.py

# Option 3: Minimal (lightest footprint)
pip install flask
python dashboard_minimal.py

# Option 4: Simple web server with charts
python dashboard.py
```

Then open your browser and go to: **http://localhost:5000** or **http://localhost:8501** (Streamlit)

---

## 🎯 What You'll See

The dashboard tracks:

- ✅ **Total episodes collected** 
- 📊 **Catch rate percentage**
- ⏱️ **Average survival time** per episode
- ⚡ **Response latency**
- 📈 **Performance trends** over time (charts)
- 🎖️ **Learning milestone** (Starter → Learner → Advanced → Mastery)

---

## 📊 Learning Milestones

| Stage | Catch Rate | Description | Color Code |
|-------|------------|-------------|-----------|
| 🟢 Starter | 10-20% | Scripted behavior only | Green |
| 🟡 Learner | 25-40% | After simulator training | Yellow |
| 🔵 Advanced | 35-50% | Good real-world performance | Blue |
| 🟢 Mastery | >50% | Excellent catch rate | Green |

---

## 🔧 Usage Workflow

1. **Initial Setup** (one-time):
   ```bash
   pip install flask numpy pandas matplotlib streamlit
   # Or just: pip install -r requirements-dashboard.txt
   ```

2. **Train Baseline**:
   ```bash
   python train_baseline.py --steps 50000 --out baseline_policy
   ```

3. **Deploy to Pi and Collect Episodes**:
   ```bash
   python run_car.py --policy baseline_policy.zip --explore
   # When prompted, type 'y' for valid catches
   ```

4. **View Dashboard**:
   ```bash
   streamlit run dashboard_streamlit.py
   # or: python dashboard_webapp.py
   # Open browser at localhost:8501 or 5000
   ```

5. **After Collecting Data** (every ~1,000 real steps):
   ```bash
   scp -r pi:/path/to/logs/ ./logs/  # Copy from Pi to laptop
   python finetune.py --policy baseline_policy.zip --logs-dir logs --updates 2000
   scp policy_new.zip pi:/path/to/rat-racer/  # Upload new policy back
   ```

6. **Repeat**: Collect more episodes → Dashboard shows improvement!

---

## 🖥️ Display Options

### On Pi (monitor connected to TV):
```bash
# Start dashboard with Streamlit
streamlit run dashboard_streamlit.py

# Or use Flask (works without monitor)
python dashboard_webapp.py

# For kiosk mode (full screen on boot), add to crontab:
echo "@reboot streamlit run /home/pi/rat-racer/dashboard_streamlit.py --server.port 8501 --server.address 0.0.0.0" | crontab -
```

### Network Access:
- Dashboards listen on all interfaces (`0.0.0.0`)
- Access from laptop: `ssh pi@your-pi-ip` then view dashboard
- Or forward port on router for remote access

---

## 📁 File Locations

| File | Purpose | Location |
|------|---------|----------|
| `dashboard_streamlit.py` | Full dashboard with charts | `/Repos/rat-racer/` |
| `dashboard_webapp.py` | Flask-based, good middle ground | `/Repos/rat-racer/` |
| `dashboard_minimal.py` | Lightest version, basic stats only | `/Repos/rat-racer/` |
| `dashboard.py` | Simple HTML dashboard | `/Repos/rat-racer/` |
| `logs/*.npz` | Episode data files | `/path/to/rat-racer/logs/` |

---

## 🎨 Dashboard Features Comparison

| Feature | Streamlit | Flask Web App | Minimal | Simple Flask |
|---------|-----------|---------------|---------|--------------|
| Beautiful charts | ✅ | ⚡ Basic | ❌ | ✅ Basic |
| Auto-refresh | ✅ | Manual | Manual | Manual |
| Milestone badges | ✅ | ✅ | ✅ | ✅ |
| Episode list | ✅ | ✅ | ✅ | ✅ |
| Training tips | ✅ | ✅ | ❌ | ❌ |
| Dependencies | 4 packages | 2-3 packages | 1 package | 0 packages* |
| Recommended for Pi | ✅✅⭐ | ✅ | ✅ | ✅ |

\*Minimal needs only Flask installed. Others need numpy, pandas, matplotlib.

---

## 🚀 Pro Tips

1. **Auto-refresh on Pi**: Create a cron job or use `nohup` to keep dashboard running
2. **Display size**: Dashboards work well in full browser window (like kiosk mode)
3. **Data sync**: Dashboard auto-updates when you refresh - no need for complex polling
4. **Backup**: Dashboard state is cached, so page reload still shows latest data for 30 seconds

---

## 📖 Example Output

```
==========================================================
🐭 Rat Racer Post-Training Dashboard
==========================================================

✅ Loaded 12 episode(s) from logs/
   Successful catches: 7/12
   Catch rate: 58.3%

🚀 Starting dashboard server...
📱 Open your browser and go to: http://localhost:5000
==========================================================
```

**Then in browser, you'll see:**
- 🟢 **Mastery Stage** badge (because >50% catch rate!)
- Progress bar at 58.3%
- Recent episode list showing catches
- Training recommendations
- Performance charts

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| "No episode data found" | Run car first: `python run_car.py --policy <policy>` |
| Port already in use | Change port: add `--server.port 8502` for Streamlit, or edit Flask app |
| No matplotlib charts | Install: `pip install matplotlib` |
| Permission denied on Pi | Run as user or check permissions on dashboard file |

---

## 📄 Dependencies

### Full features (Streamlit):
```bash
pip install streamlit pandas numpy matplotlib
```

### Flask versions (lighter):
```bash
pip install flask numpy pandas  # matplotlib optional for charts
```

### Minimal version:
```bash
pip install flask  # Just needs Flask!
```

---

## 🎉 Celebrating Milestones

When you hit each milestone, consider:

- **Starter (10-20%)**: Great start! Keep collecting data.
- **Learner (25-40%)**: Solid progress - time to fine-tune.
- **Advanced (35-50%)**: Excellent performance! Share with friends!
- **Mastery (>50%)**: You've built a capable AI cat catcher 🐭

---

## 💡 Next Steps

1. Collect more episodes on your Pi
2. Fine-tune with new policy using `finetune.py`
3. Upload improved policy back to Pi
4. Watch dashboard metrics improve!
5. Repeat until you reach Mastery stage

**Happy cat-catching! 🐱🐭**
