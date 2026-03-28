#!/bin/bash
#
# NW Irrigation Cron Installation Script
# Installs the daily check workflow into the system cron scheduler.
#
# Usage: ./install_cron.sh [--uninstall] [--dry-run]
#

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKFLOW_SCRIPT="${SCRIPT_DIR}/nw_irrigation_daily_check.py"
PYTHON_BIN="/mnt/afs_toolcall/zhoulin3/miniconda3/bin/python"
LOG_FILE="/var/log/nw_irrigation_daily.log"
CRON_ENTRY="0 5 * * * ${PYTHON_BIN} ${WORKFLOW_SCRIPT} >> ${LOG_FILE} 2>&1"
CRON_COMMENT="# North-West Sector Irrigation - Daily Check at 05:00"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "=================================================="
echo "NW Irrigation Daily Check - Cron Installation"
echo "=================================================="

# Check for --uninstall flag
if [[ "$1" == "--uninstall" ]]; then
    echo -e "${YELLOW}Uninstalling cron job...${NC}"
    (crontab -l 2>/dev/null | grep -v "${WORKFLOW_SCRIPT}") | crontab -
    echo -e "${GREEN}Cron job removed successfully.${NC}"
    exit 0
fi

# Check for --dry-run flag
if [[ "$1" == "--dry-run" ]]; then
    echo -e "${YELLOW}Dry run mode - showing cron entry that would be installed:${NC}"
    echo "${CRON_COMMENT}"
    echo "${CRON_ENTRY}"
    exit 0
fi

# Verify workflow script exists
if [[ ! -f "${WORKFLOW_SCRIPT}" ]]; then
    echo -e "${RED}Error: Workflow script not found at ${WORKFLOW_SCRIPT}${NC}"
    exit 1
fi

# Verify Python exists
if [[ ! -x "${PYTHON_BIN}" ]]; then
    echo -e "${RED}Error: Python not found at ${PYTHON_BIN}${NC}"
    exit 1
fi

# Check if cron is installed
if ! command -v crontab &> /dev/null; then
    echo -e "${RED}Error: crontab command not found. Is cron installed?${NC}"
    exit 1
fi

# Show what will be installed
echo ""
echo "The following cron entry will be installed:"
echo "--------------------------------------------------"
echo "${CRON_COMMENT}"
echo "${CRON_ENTRY}"
echo "--------------------------------------------------"
echo ""

# Check if entry already exists
if crontab -l 2>/dev/null | grep -q "${WORKFLOW_SCRIPT}"; then
    echo -e "${YELLOW}Warning: Cron entry already exists. Updating...${NC}"
fi

# Install cron entry
(crontab -l 2>/dev/null | grep -v "${WORKFLOW_SCRIPT}"; echo "${CRON_COMMENT}"; echo "${CRON_ENTRY}") | crontab -

echo -e "${GREEN}Cron job installed successfully!${NC}"
echo ""
echo "Schedule: Daily at 05:00 (5:00 AM)"
echo "Log file: ${LOG_FILE}"
echo ""
echo "To verify installation:"
echo "  crontab -l"
echo ""
echo "To view logs:"
echo "  tail -f ${LOG_FILE}"
echo ""
echo "To uninstall:"
echo "  $0 --uninstall"
echo ""
echo "=================================================="
