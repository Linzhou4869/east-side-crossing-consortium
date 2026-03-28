#!/usr/bin/env python3
"""
North-West Sector Irrigation Management System
Daily Scheduled Workflow - Morning Check

Executes water demand algorithm checks at 05:00 local time.
Designed to be called via cron scheduler.

Usage:
    python workflows/nw_irrigation_daily_check.py

Cron entry (run at 05:00 daily):
    0 5 * * * /path/to/python /path/to/workflows/nw_irrigation_daily_check.py >> /var/log/nw_irrigation.log 2>&1
"""

import sys
import os
from datetime import datetime
from pathlib import Path

# Add src directory to path for imports
script_dir = Path(__file__).parent
project_root = script_dir.parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from water_demand import (
    WaterDemandCalculator,
    AlertLevel,
    IrrigationAlert
)


class IrrigationWorkflowLogger:
    """Logger for irrigation workflow execution."""

    def __init__(self, log_prefix: str = "NW-IRRIGATION"):
        self.log_prefix = log_prefix

    def _format_timestamp(self) -> str:
        """Format current timestamp for logs."""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def info(self, message: str):
        """Log informational message."""
        print(f"[{self._format_timestamp()}] [{self.log_prefix}] [INFO] {message}")

    def warning(self, message: str):
        """Log warning message."""
        print(f"[{self._format_timestamp()}] [{self.log_prefix}] [WARN] {message}")

    def error(self, message: str):
        """Log error message."""
        print(f"[{self._format_timestamp()}] [{self.log_prefix}] [ERROR] {message}")

    def alert(self, message: str):
        """Log critical alert message."""
        print(f"[{self._format_timestamp()}] [{self.log_prefix}] [ALERT] {message}")


class NWIrrigationDailyCheck:
    """
    Daily irrigation check workflow for North-West sector.

    Executes water demand calculations and triggers alerts
    when thresholds are exceeded.
    """

    def __init__(self, sector_id: str = "NW-001"):
        self.sector_id = sector_id
        self.calculator = WaterDemandCalculator(sector_id=sector_id)
        self.logger = IrrigationWorkflowLogger()
        self.alerts_triggered = []

    def get_sensor_readings(self) -> dict:
        """
        Retrieve current sensor readings.

        TODO: Replace with actual sensor API calls.
        Currently returns placeholder values for testing.

        Returns:
            Dictionary with soil_moisture_depletion and ambient_temperature
        """
        # Placeholder values - replace with actual sensor integration
        # Example: call to IoT sensor API, database query, etc.
        return {
            'soil_moisture_depletion': 5.2,  # mm/day
            'ambient_temperature': 28.5,     # °C
            'sensor_timestamp': datetime.now(),
            'sensor_status': 'OK'
        }

    def run_water_demand_check(self, readings: dict) -> dict:
        """
        Execute water demand calculation with current readings.

        Args:
            readings: Dictionary with sensor data

        Returns:
            Calculation result from WaterDemandCalculator
        """
        result = self.calculator.calculate_water_demand(
            soil_moisture_depletion=readings['soil_moisture_depletion'],
            ambient_temperature=readings['ambient_temperature']
        )
        return result

    def process_alerts(self, result: dict):
        """
        Process and handle triggered alerts.

        Args:
            result: Water demand calculation result
        """
        if result['alert_triggered']:
            alert = IrrigationAlert(
                alert_type=result['alert_type'],
                current_value=result.get('soil_moisture_depletion')
                    if result['alert_type'] == 'SOIL_MOISTURE'
                    else result.get('ambient_temperature'),
                threshold=(
                    self.calculator.soil_moisture_threshold
                    if result['alert_type'] == 'SOIL_MOISTURE'
                    else self.calculator.temperature_threshold
                ),
                unit='mm/day' if result['alert_type'] == 'SOIL_MOISTURE' else '°C'
            )

            alert_message = alert.generate_message()
            self.alerts_triggered.append({
                'type': result['alert_type'],
                'level': result['alert_level'].name,
                'message': alert_message,
                'timestamp': result['timestamp']
            })

            if result['alert_level'] == AlertLevel.CRITICAL:
                self.logger.alert(alert_message)
            else:
                self.logger.warning(alert_message)

            # TODO: Add notification integrations here
            # Examples:
            # - Send SMS to field operators
            # - Email notification to supervisors
            # - Push notification to mobile app
            # - Update dashboard status
            # - Trigger automated irrigation adjustment

    def generate_report(self, readings: dict, result: dict) -> str:
        """
        Generate daily check report.

        Args:
            readings: Sensor readings
            result: Water demand calculation result

        Returns:
            Formatted report string
        """
        report_lines = [
            "=" * 60,
            "NORTH-WEST SECTOR IRRIGATION - DAILY CHECK REPORT",
            "=" * 60,
            f"Sector ID: {self.sector_id}",
            f"Check Time: {result['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}",
            f"Sensor Status: {readings.get('sensor_status', 'UNKNOWN')}",
            "-" * 60,
            "SENSOR READINGS:",
            f"  Soil Moisture Depletion: {readings['soil_moisture_depletion']:.2f} mm/day",
            f"  Ambient Temperature: {readings['ambient_temperature']:.2f} °C",
            "-" * 60,
            "CALCULATION RESULTS:",
            f"  Water Demand: {result['water_demand']:.2f} units",
            f"  Alert Status: {'TRIGGERED' if result['alert_triggered'] else 'NORMAL'}",
        ]

        if result['alert_triggered']:
            report_lines.extend([
                f"  Alert Type: {result['alert_type']}",
                f"  Alert Level: {result['alert_level'].name}",
            ])

        if self.alerts_triggered:
            report_lines.extend([
                "-" * 60,
                "ALERTS TRIGGERED:",
            ])
            for alert in self.alerts_triggered:
                report_lines.append(f"  [{alert['level']}] {alert['type']}: {alert['message']}")

        report_lines.append("=" * 60)

        return "\n".join(report_lines)

    def execute(self) -> int:
        """
        Execute the complete daily check workflow.

        Returns:
            Exit code (0 for success, 1 for alerts triggered, 2 for errors)
        """
        try:
            self.logger.info(f"Starting daily check for sector {self.sector_id}")

            # Step 1: Get sensor readings
            readings = self.get_sensor_readings()
            self.logger.info(
                f"Sensor readings received: "
                f"soil_moisture={readings['soil_moisture_depletion']:.2f} mm/day, "
                f"temp={readings['ambient_temperature']:.2f} °C"
            )

            # Step 2: Run water demand calculation
            result = self.run_water_demand_check(readings)
            self.logger.info(
                f"Water demand calculated: {result['water_demand']:.2f} units"
            )

            # Step 3: Process any triggered alerts
            self.process_alerts(result)

            # Step 4: Generate and log report
            report = self.generate_report(readings, result)
            self.logger.info("Daily check completed")
            print(report)

            # Return appropriate exit code
            if self.alerts_triggered:
                has_critical = any(
                    a['level'] == 'CRITICAL' for a in self.alerts_triggered
                )
                return 1 if has_critical else 0
            return 0

        except Exception as e:
            self.logger.error(f"Workflow execution failed: {str(e)}")
            return 2


def main():
    """Main entry point for the workflow."""
    workflow = NWIrrigationDailyCheck(sector_id="NW-001")
    exit_code = workflow.execute()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
