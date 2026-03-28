# North-West Sector Irrigation Workflows

Scheduled automation workflows for irrigation management.

## Daily Check Workflow

Executes mandatory camera validation and water demand algorithm checks every morning at 05:00 local time.

### Workflow Sequence

1. **Camera Validation (Mandatory Gate)** - Verifies equipment integrity via 4 camera nodes
2. **Sensor Reading Acquisition** - Retrieves soil moisture and temperature data
3. **Water Demand Calculation** - Runs core irrigation algorithm
4. **Alert Processing** - Handles threshold violations

**If camera validation fails, the workflow HALTS and does not proceed to water demand calculations.**

### Setup Cron Schedule

1. Open crontab editor:
   ```bash
   crontab -e
   ```

2. Add the following entry:
   ```cron
   # North-West Sector Irrigation - Daily Check at 05:00
   0 5 * * * /mnt/afs_toolcall/zhoulin3/miniconda3/bin/python /mnt/afs_toolcall/zhoulin3/.openclaw/workspaces/gendata-worker-2/workflows/nw_irrigation_daily_check.py >> /var/log/nw_irrigation_daily.log 2>&1
   ```

### Cron Schedule Format

```
┌───────────── minute (0 - 59)
│ ┌───────────── hour (0 - 23)
│ │ ┌───────────── day of month (1 - 31)
│ │ │ ┌───────────── month (1 - 12)
│ │ │ │ ┌───────────── day of week (0 - 6) (Sunday = 0)
│ │ │ │ │
│ │ │ │ │
* * * * * command to execute
```

### Current Schedule

| Field | Value | Meaning |
|-------|-------|---------|
| Minute | `0` | At minute 0 |
| Hour | `5` | At 05:00 (5 AM) |
| Day | `*` | Every day |
| Month | `*` | Every month |
| Weekday | `*` | Every day of week |

### Log Output

Logs are appended to `/var/log/nw_irrigation_daily.log`:

```
[2026-03-28 05:00:01] [NW-IRRIGATION] [INFO] Starting daily check for sector NW-001
[2026-03-28 05:00:01] [NW-IRRIGATION] [INFO] Sensor readings received: soil_moisture=5.20 mm/day, temp=28.50 °C
[2026-03-28 05:00:01] [NW-IRRIGATION] [INFO] Water demand calculated: 5.46 units
[2026-03-28 05:00:01] [NW-IRRIGATION] [INFO] Daily check completed
```

### Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Success, all checks passed |
| `1` | Critical water demand alert |
| `2` | Workflow execution error |
| `3` | Camera validation failed (workflow halted) |

### Manual Testing

Run the workflow manually:

```bash
cd /mnt/afs_toolcall/zhoulin3/.openclaw/workspaces/gendata-worker-2
python workflows/nw_irrigation_daily_check.py
```

### Verify Cron is Running

```bash
# Check cron service status
systemctl status cron

# View cron logs
grep CRON /var/log/syslog

# List current user's cron jobs
crontab -l
```

### Camera Validation

The workflow includes mandatory camera validation before proceeding:

| Camera ID | Location | Equipment Zone |
|-----------|----------|----------------|
| NW-CAM-001 | North Gate | Main Valve Cluster |
| NW-CAM-002 | Pump Station A | Pump Array 1 |
| NW-CAM-003 | Pump Station B | Pump Array 2 |
| NW-CAM-004 | Flow Meter Station | Primary Flow Meters |

**Validation Checks:**
1. Connection verification (RTSP stream accessible)
2. Frame capture (valid image data)
3. Equipment visibility (critical equipment in frame)

**Failure Behavior:**
- Logs detailed failure report
- Halts workflow execution
- Returns exit code 3
- Does NOT proceed to water demand calculations

### Integration Points

The workflow has TODO markers for integrating:

- **Camera RTSP**: Implement actual RTSP connection checks in `_validate_camera_connection()`
- **Frame Capture**: Implement OpenCV-based frame capture in `_capture_frame()`
- **Equipment Detection**: Implement computer vision for equipment visibility in `_check_equipment_visibility()`
- **Sensor API**: Replace `get_sensor_readings()` with actual IoT sensor calls
- **Notifications**: Add SMS/email/push notifications in `process_alerts()`
- **Dashboard**: Update monitoring dashboard with results
- **Irrigation Control**: Trigger automated valve adjustments

## Files

| File | Purpose |
|------|---------|
| `nw_irrigation_daily_check.py` | Main workflow script |
| `install_cron.sh` | Cron installation helper |
| `README.md` | This documentation |
| `src/camera_validation.py` | Camera validation module |
| `tests/test_camera_validation.py` | Camera validation tests (37 tests) |
| `tests/test_workflow.py` | Workflow integration tests (35 tests) |
