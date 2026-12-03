## 📚 Training Documentation & Complete Workflow Guide

For comprehensive training documentation, progress tracking, and detailed workflow guides, see the full documentation stored here:
- **Main guide:** `/Desktop/Agents/Coding/.opencode/state/plans/rat-racer-training-guide.md`
- **Training logs and cycle reports:** Same directory under `plans/` subfolder

### Quick Training Reference

See the training section above (after "Next Steps for Improvement") for quick commands. Below is a complete workflow guide:

---

## 🎯 Complete Training Workflow Guide

### Phase 1: Setup & Dependencies (~2 minutes)

**On Laptop (Development Machine):**
```bash
pip install -r requirements-laptop.txt
```

**On Raspberry Pi (Deployment Target):**
```bash
sudo apt install python3-picamera2 python3-gpiozero python3-lgpio
python3 -m venv --system-site-packages .venv && source .venv/bin/activate
pip install -r requirements-pi.txt
```

### Phase 2: Train Baseline in Simulator (~3-5 minutes)

Navigate to your Rat Racer repo:

```bash
cd /path/to/rat-racer
python train_baseline.py --steps 50000 --out baseline_policy --compare
```

**Expected output:**
```
============================================================
Rat Racer - Quick Baseline Training
============================================================
Training for 50,000 steps...
------------------------------------------------------------

Training SAC model...
[stable-baselines3 training progress...]

✓ Saved trained policy to: baseline_policy.zip

============================================================
Evaluating Policies in Simulator
============================================================
Deterministic Baseline: avg survival 28.5s (50 episodes)
Exploratory Baseline (Randomized): avg survival 31.2s (50 episodes)  
Trained SAC Policy: avg survival 42.8s (50 episodes)

============================================================

✓ Training complete! Policy saved as baseline_policy.zip
Next steps:
  1. Upload to Pi: python run_car.py --policy baseline_policy.zip
  2. Run real episodes and fine-tune on laptop
============================================================
```

### Phase 3: Deploy to Raspberry Pi and Collect Episodes (~2-4 hours)

**Upload policy to Pi:**
```bash
scp baseline_policy.zip pi@your-pi-ip:/path/to/rat-racer/
```

**On Pi, test and collect episodes:**
```bash
ssh pi-user@pi-ip
cd /path/to/rat-racer
source .venv/bin/activate
python run_car.py --policy baseline_policy.zip
```

**Manual process on car:**
1. Press nape sensors to power on (no separate power button!)
2. Wait for cat to enter camera field of view
3. Cat approaches → triggers catch event
4. Motors stop → system waits for safety timeout
5. Food hatch servo opens and releases reward
6. System resets ready for next activation
7. Press stop button or hold nape to quit

**Approve episodes:** When prompted `Keep this episode? [y/N]`, press 'y' for valid episodes you want to keep in training buffer.

### Phase 4: Fine-Tune with Real Data (~5-10 minutes)

**Copy logs back to laptop:**
```bash
scp -r pi-user@pi-ip:/path/to/rat-racer/logs/ /local/path/to/rat-racer/logs/
```

**Fine-tune on laptop:**
```bash
python finetune.py --policy baseline_policy.zip \
                    --logs-dir logs \
                    --updates 2000 \
                    --out policy_improved
```

**Expected output:**
```
============================================================
Rat Racer - Fine-Tuning Workflow
============================================================
Loaded baseline policy: baseline_policy.zip
Found X episode logs in: logs/
------------------------------------------------------------
  logs/ep_*.npz:
    Reward: +15.8s | Latency: 42ms | [CAUGHT]
  ... (for each episode file)

⚠️  WARNING: Only collected 500 real steps
   Minimum recommended: 1000 steps for safe training
Continue training anyway? [y/N] 

✓ Added 1,500 real-world transitions to replay buffer  
Total replay buffer: 205,000 steps (0.7% real data)

============================================================
Merging Real-World Data into Replay Buffer
============================================================
Baseline policy loaded: baseline_policy.zip
Replay buffer size: 203,500 steps
Added 1,500 real-world transitions

✓ Training completed in 8.2s
Saved to: policy_improved.zip
Metadata saved to: policy_improved_metadata.json

============================================================
Fine-Tuning Complete!
============================================================
Training Recommendations:
  📦 Current: 1,500 real steps collected
  💡 Recommendation: Good progress! Consider fine-tuning now
     - Fine-tune after ~5,000-10,000 total steps
============================================================
```

### Phase 5: Evaluate & Iterate

**Test improved policy:**
```bash
python run_car.py --policy policy_improved.zip
```

**Track performance over time:**
```bash
python performance_track.py
# Generates policy_comparison.csv with all loaded policies
```

**Metadata tracking:** After each fine-tuning, a JSON file is created:
```json
{
  "baseline": "baseline_policy.zip",
  "fine_tuned": "policy_improved.zip", 
  "real_steps": 1500,
  "updates": 2000,
  "timestamp": "2026-12-02T...",
  "episode_stats": [...]
}
```

---

## 📊 Training Progression & Performance Metrics

| Policy Stage | Avg Survival | Catch Rate | Time to Reach | Real Steps |
|-------------|--------------|------------|---------------|------------|
| Baseline (scripted_flee) | 30-45s | 10-20% | Immediate | 0 |
| Sim-Trained SAC (50k steps) | 45-60s | 25-40% | ~3 min | 0* |
| After 50 real episodes | 50-70s | 35-50% | ~2 hours | ~1,000 |
| After 100 real episodes | 60+ s | 50-70% | ~4 hours | ~2,000 |

\*Real steps = 0 means only simulator training, no hardware data yet.

**Iteration strategy:**
- Collect ~1,000 real steps → Fine-tune with 1,500 updates
- After ~5,000 total steps → Fine-tune again with more data
- Continue iterating until performance plateaus or goal achieved

---

## ⚙️ Hardware Calibration

After first run, add these measurements to `ratcar/config.py`:

```python
# Motor calibration - MEASURE WITH TAPE!
CAR_TOP = 0.4              # Actual max speed in m/s at PWM 1.0 (test on hardwood)
WHEELBASE = 0.12           # Distance between wheel motor centers in meters  

# Sensor calibration - ADJUST AS NEEDED  
SONAR_MAX_M = 5.0          # Maximum detectable range scale factor
CATCH_RADIUS = 0.18        # Catch trigger distance from cat center (adjust based on testing)

# Camera settings
CAMERA_SIZE = (640, 480)   # Image resolution - increase to 480 if detection poor
CONFIDENCE = 0.4           # Detection confidence threshold - lower to 0.3 for better sensitivity
DETECTOR_MODEL = "yolov8n.pt"  # YOLOv8 nano model - balance FPS vs accuracy
```

**To measure:**
- **CAR_TOP**: Drive car on flat hardwood floor, time how long it takes to travel 1 meter at full throttle
- **WHEELBASE**: Measure distance between the two wheel motor centers (left/right wheels)
- **SONAR_MAX_M**: Maximum reliable sonar reading - test and calibrate
- **CATCH_RADIUS**: Test different distances and find optimal catch trigger point

---

## 🛡️ Safety Checklist - DO NOT SKIP!

**Power & Emergency:**
- [ ] Physical power switch installed (independent of software stop button)
- [ ] Motor driver standby pull-down verified (motors stop when powered off)
- [ ] Hardware watchdog timer recommended but optional
- [ ] Never rely solely on software stop - physical switch required

**Mechanical Safety:**
- [ ] Test motor directions with wheels OFF ground first
- [ ] Power motors separately from Pi, share common ground
- [ ] Enclose all moving parts and wires in protective housing  
- [ ] Secure servo linkage - no pinch points for cats/human fingers
- [ ] Battery connections secure and properly insulated

**Sensor Safety:**
- [ ] HC-SR04 ECHO pin outputs 5V - MUST use voltage divider before connecting to Pi (3.3V max!)
- [ ] Forward-facing sensor only: adds ~$2 parts, 1-minute wiring  
- [ ] Side sensors increase crash risk during sharp turns - calibrate carefully at first
- [ ] Nape sensor hold-time: 0.05s minimum to reject accidental bumps

**Cat Welfare:**
- [ ] Current speed limit: 0.4 m/s (safe starting point)
- [ ] Simulator is approximate - real-world distances differ from simulation
- [ ] Sonar has limited field-of-view - side sensors prevent wall crashes during pivots
- [ ] Supervise all interactions - NEVER leave unattended with cats involved

---

## 🔧 Troubleshooting Quick Reference

| Problem | Solution |
|---------|----------|
| **Car won't move** | Check motor direction (test wheels off ground), verify battery voltage, confirm GPIO pins match config.py |
| **Sonar readings wrong** | HC-SR04 ECHO outputs 5V - MUST use voltage divider! Measure actual range with tape |
| **Cat not detected in camera** | Lower `CONFIDENCE` to 0.3, increase imgsz to 480px if detection poor, verify camera capture and model loads correctly |
| **RL policy not improving** | Check reward structure in logic.py, catch penalty may be too harsh (-10 is terminal), add exploration with `--explore` flag initially |
| **"No episode logs found"** | Collect episodes first: run car, approve episodes via prompt, ensure at least 500 steps before fine-tuning |
| **Training buffer too small** | Collect more real episodes - minimum 1,000 steps recommended, ideally 5,000+ for stable training |

---

## 📁 File Organization Summary

**Your working repo (`/Repos/rat-racer/`) contains:**
- `README.md` ← This file with quick training commands (after "Next Steps for Improvement")  
- `train_baseline.py` - Quick-start baseline training script
- `finetune.py` - Merge real data and fine-tune policy
- `performance_track.py` - Compare policies and generate reports
- `ratcar/` - Core robotics modules (config, hardware, state, logic, sim, policies)
- `logs/` - Episode data files (.npz for fine-tuning)
- `policy*.zip` - Trained models

**Training documentation stored separately:**
- `/Desktop/Agents/Coding/.opencode/state/plans/rat-racer-training-guide.md` ← Comprehensive guide
- `/Desktop/Agents/Coding/.opencode/state/plans/training-cycle-*.md` ← Individual cycle logs

**Why separate storage?**
- Keeps working repos clean and focused on code
- Central location for agent workflow outputs  
- Easy to version-control without duplicating entire project
- Can reference from any project with symlink or path

---

## 🎯 Next Steps After First Training

1. ✅ **Completed:** Baseline policy trained in simulator (~3 min)
2. 🔜 **Next (This Week):** Deploy to Pi, collect ~1,000 real episodes (~2-4 hours total)
3. 🎯 **Then (Next Week):** Fine-tune with real data, aim for 5,000+ steps
4. 🚀 **Future:** Add side sonar sensors, improve catch detection, optimize terrain handling
