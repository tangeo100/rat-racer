# 🎯 Training Scripts

Scripts for training, collecting data, and monitoring your Rat Racer AI's learning progress.

## 📋 Quick Reference

| Script | Purpose | Usage |
|--------|---------|-------|
| `train_baseline.py` | Train initial policy in simulator | `python train_baseline.py --steps 50000 --out baseline_policy` |
| `finetune.py` | Fine-tune with real episode data | `python finetune.py --policy <policy> --logs-dir logs` |
| `check_status.py` | Quick status check (no dashboard) | `python check_status.py` |
| `train_monitor.py` | Background monitoring & logging | Add to cron or run in loop |

## 🚀 Training Workflow

```bash
# 1. Train initial baseline policy
python train_baseline.py --steps 50000 --out baseline_policy

# 2. Deploy to Pi and collect episodes
python run_car.py --policy baseline_policy.zip --explore

# 3. Check progress (without dashboard)
python check_status.py

# 4. Monitor continuously (add to crontab or background)
while true; do sleep 300 && python train_monitor.py; done &

# 5. After ~1000 steps, fine-tune on laptop
scp -r pi:/path/to/logs/ ./logs/
python finetune.py --policy baseline_policy.zip --logs-dir logs --updates 2000

# 6. Upload improved policy back to Pi
scp policy_real.zip pi:/path/to/rat-racer/
```

## 📊 Status Files

After running `train_monitor.py` or `check_status.py`:

- **logs/training_status.json**: Current progress saved as JSON
- **training.log** (if cron is configured): Training history

## 🔄 Auto-Fine-Tune Setup (Optional)

Add to crontab for automatic fine-tuning when thresholds reached:

```bash
# Edit crontab: crontab -e

# Check every 5 minutes, auto-fine-tune at 2000 steps
*/5 * * * * python check_status.py >> /path/to/training.log 2>&1
```

## 💡 Notes

- All training scripts are in this directory for organization
- Original scripts copied to `/training/` with updated imports
- Keep `logs/` directory clean for fine-tuning operations
