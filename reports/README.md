# Workflow Execution Reports

This directory contains comprehensive reports generated after each daily workflow execution.

## Report Contents

Each report includes:
1. Date & Time of execution
2. Sector ID
3. Water demand calculation results
4. Camera validation results
5. Alert status and triggered alerts
6. Overall system status

## Formats

- **Markdown (.md)** - Human-readable
- **JSON (.json)** - Machine-readable
- **Text (.txt)** - Plain text

## System Status

| Status | Description |
|--------|-------------|
| OPERATIONAL | All checks passed |
| DEGRADED | Water demand alerts |
| CRITICAL | Camera failure or critical alert |
| OFFLINE | Execution failed |

See `AUTOMATION_PROTOCOL_SUMMARY.md` for complete documentation.
