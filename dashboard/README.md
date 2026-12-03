# 🐭 Rat Racer Dashboard

Web interfaces to monitor your AI's learning progress after each play session.

## 📋 Quick Start

### On Raspberry Pi:

```bash
# Install dependencies
pip install flask numpy pandas matplotlib streamlit

# Choose one dashboard:

# Option 1: Full Streamlit (Recommended - beautiful charts)
streamlit run dashboard_streamlit.py

# Option 2: Flask Web App (Good balance of features)
python dashboard_webapp.py

# Option 3: Minimal (Lightest footprint)
pip install flask
python dashboard_minimal.py

# Option 4: Simple HTML (No external deps)
python dashboard.py
```

Then open browser at: **http://localhost:5000** or **http://localhost:8501**

## 📊 What You'll See

- ✅ Total episodes collected
- 📈 Catch rate percentage  
- ⏱️ Average survival time
- ⚡ Response latency
- 🎖️ Learning milestone badges (Starter → Learner → Advanced → Mastery)
- 📉 Performance trends over time (charts in Streamlit/Flask versions)

## 🎯 Learning Milestones

| Stage | Catch Rate | Description | Icon |
|-------|------------|-------------|------|
| 🟢 Starter | 10-20% | Scripted behavior only | Green |
| 🟡 Learner | 25-40% | After simulator training | Yellow |
| 🔵 Advanced | 35-50% | Good real-world performance | Blue |
| 🟢 Mastery | >50% | Excellent catch rate | Green |

## 💻 Usage Workflow

1. **Collect episodes** on Pi:
   ```bash
   python run_car.py --policy policy.zip --explore
   # Approve catches when prompted (type 'y')
   ```

2. **Start dashboard** to view progress:
   ```bash
   streamlit run dashboard_streamlit.py  # Port 8501
   # or
   python dashboard_webapp.py             # Port 5000
   ```

3. **After fine-tuning**, upload new policy and continue collecting

## 📁 Dashboard Files

| File | Purpose | Dependencies |
|------|---------|--------------|
| `dashboard_streamlit.py` | Full dashboard with auto-refresh, charts | streamlit, pandas, numpy, matplotlib |
| `dashboard_webapp.py` | Flask-based with charts | flask, numpy, pandas, matplotlib |
| `dashboard_minimal.py` | Basic stats only | Just Flask |
| `dashboard.py` | Simple HTML + basic charts | Standard library only |

## 🔧 Advanced Usage

### Auto-refresh on Pi (Cron):

```bash
# Add to crontab for auto-refresh every 5 minutes
crontab -e

# Add this line:
*/5 * * * * streamlit run /path/to/dashboard_streamlit.py --server.port 8501 &
```

### Network Access from Laptop:

Dashboard listens on `0.0.0.0` by default. From another machine:
```bash
ssh pi@your-pi-ip
open http://your-pi-ip:5000
```

## 📖 See More Details

For complete documentation, installation tips, and troubleshooting, see the main project README or run:
```bash
cat DASHBOARD_README.md
```

---

## 🎨 Dashboard Comparison

| Feature | Streamlit | Flask Web App | Minimal | Simple HTML |
|---------|-----------|---------------|---------|--------------|
| Charts | ✅ Yes | ⚡ Basic charts | ❌ None | ✅ Basic only |
| Auto-refresh | ✅ 30s interval | Manual refresh | Manual | Manual |
| Milestones | ✅ With badges | ✅ Badges | ✅ Text | ✅ Text |
| Dependencies | 4 packages | 3-4 packages | 1 package | 0 extra |
| Recommended for Pi | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | ⭐ |

Happy cat-catching! 🐭🐱
