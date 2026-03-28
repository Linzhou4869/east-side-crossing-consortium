# Workflow Execution Reports

This directory contains comprehensive reports generated after each daily workflow execution.

## Report Structure

Reports are generated automatically after each successful (or failed) workflow execution at 05:00 daily.

### Filename Format

```
{SECTOR_ID}_daily_report_{YYYYMMDD}_{HHMMSS}.{format}
```

Example: `NW-001_daily_report_20260328_050001.md`

### Available Formats

| Format | Extension | Description |
|--------|-----------|-------------|
| Markdown | `.md` | Human-readable report with formatting |
| JSON | `.json` | Machine-readable for programmatic access |
| Text | `.txt` | Plain text for simple viewing |

## Report Contents

Each report includes:

1. **Execution Summary**
   - Date & Time of execution
   - Sector ID
   - Overall System Status

2. **Water Demand Calculation Results**
   - Water demand (units)
   - Soil moisture depletion (mm/day)
   - Ambient temperature (°C)
   - Alert status

3. **Camera Validation Results**
   - Total cameras checked
   - Pass/fail count
   - Per-camera status with frame quality

4. **Alert Status**
   - List of triggered alerts
   - Alert type and severity level
   - Alert messages

5. **Overall System Status**
   - OPERATIONAL: All checks passed
   - DEGRADED: Water demand alerts triggered
   - CRITICAL: Camera failure or critical alert
   - OFFLINE: Workflow execution failed

## System Status Definitions

| Status | Description |
|--------|-------------|
| **OPERATIONAL** | All systems operational. Camera validation passed and no critical water demand alerts. |
| **DEGRADED** | System degraded. Water demand alerts triggered. Review alert details and take appropriate action. |
| **CRITICAL** | CRITICAL - System requires immediate attention. Camera validation failed or critical water demand alert triggered. |
| **OFFLINE** | System offline. Workflow execution failed. |

## Accessing Reports

### Latest Report

```bash
# Most recent markdown report
ls -t reports/*.md | head -1

# Most recent JSON report
ls -t reports/*.json | head -1
```

### Reports by Date

```bash
# All reports from a specific date
ls reports/*_20260328_*
```

### View Report

```bash
# Markdown (formatted)
cat reports/NW-001_daily_report_20260328_050001.md

# JSON (parsed)
jq . reports/NW-001_daily_report_20260328_050001.json

# Text
cat reports/NW-001_daily_report_20260328_050001.txt
```

## Retention Policy

Reports are retained indefinitely. Implement log rotation if disk space becomes a concern:

```bash
# Keep only last 30 days of reports
find reports/ -name "*.md" -mtime +30 -delete
find reports/ -name "*.json" -mtime +30 -delete
```

## Integration

Reports can be:
- Emailed to stakeholders
- Uploaded to monitoring dashboards
- Parsed for automated alerting
- Archived for compliance/auditing

## Directory Structure

```
reports/
├── README.md
├── NW-001_daily_report_20260328_050001.md
├── NW-001_daily_report_20260328_050001.json
├── NW-001_daily_report_20260328_050001.txt
└── ...
```
