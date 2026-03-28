# North-West Sector Irrigation Workflows

Scheduled automation workflows for irrigation management.

## Daily Check Workflow

Executes water demand algorithm checks every morning at 05:00 local time.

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
| `0` | Success, no critical alerts |
| `1` | Critical alert triggered |
| `2` | Workflow execution error |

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

### Integration Points

The workflow has TODO markers for integrating:

- **Sensor API**: Replace `get_sensor_readings()` with actual IoT sensor calls
- **Notifications**: Add SMS/email/push notifications in `process_alerts()`
- **Dashboard**: Update monitoring dashboard with results
- **Irrigation Control**: Trigger automated valve adjustments

## Files

| File | Purpose |
|------|---------|
| `nw_irrigation_daily_check.py` | Main workflow script |
| `README.md` | This documentation |
