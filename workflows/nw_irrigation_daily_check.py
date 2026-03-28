#!/usr/bin/env python3
"""
North-West Sector Irrigation Management System
Daily Scheduled Workflow - Morning Check

Executes camera validation and water demand algorithm checks at 05:00 local time.
Designed to be called via cron scheduler.

Workflow Steps:
1. Camera Validation (mandatory) - Verify equipment integrity via camera nodes
2. Water Demand Calculation - Run core irrigation algorithm
3. Alert Processing - Handle threshold violations

Usage:
    python workflows/nw_irrigation_daily_check.py

Cron entry (run at 05:00 daily):
    0 5 * * * /path/to/python /path/to/workflows/nw_irrigation_daily_check.py >> /var/log/nw_irrigation.log 2>&1

Exit Codes:
    0 - Success, all checks passed
    1 - Critical alert (water demand)
    2 - Workflow execution error
    3 - Camera validation failed (workflow halted)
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
from camera_validation import (
    CameraValidator,
    ValidationStatus,
    CameraValidationResult
)
from reporting import (
    ReportGenerator,
    ReportData,
    ReportFormat,
    SystemStatus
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

    Executes camera validation and water demand calculations,
    triggering alerts when thresholds are exceeded.

    Workflow:
    1. Camera validation (mandatory gate)
    2. Water demand calculation
    3. Alert processing
    """

    # Exit codes
    EXIT_SUCCESS = 0
    EXIT_CRITICAL_ALERT = 1
    EXIT_EXECUTION_ERROR = 2
    EXIT_CAMERA_VALIDATION_FAILED = 3

    def __init__(self, sector_id: str = "NW-001", skip_camera_validation: bool = False):
        self.sector_id = sector_id
        self.calculator = WaterDemandCalculator(sector_id=sector_id)
        self.logger = IrrigationWorkflowLogger()
        self.alerts_triggered = []
        self.skip_camera_validation = skip_camera_validation
        self.camera_validator = CameraValidator.create_default_nw_config()
        self.camera_results: list[CameraValidationResult] = []
        self.report_generator = ReportGenerator()
        self.water_demand_results: dict = {}
        self.execution_timestamp = datetime.now()

    def generate_workflow_report(self) -> str:
        """
        Generate comprehensive workflow execution report.

        Returns:
            Path to saved report file
        """
        self.logger.info("Generating workflow execution report...")

        # Convert camera results to dict format for report
        camera_results_dict = []
        for result in self.camera_results:
            camera_results_dict.append({
                'camera_id': result.camera_id,
                'status': result.status.name,
                'frame_quality': result.frame_quality,
                'equipment_status': result.equipment_status,
                'message': result.message
            })

        # Determine if camera validation passed
        camera_passed = self.camera_validator.all_cameras_pass(self.camera_results)

        # Create report data
        report_data = self.report_generator.create_report_from_workflow(
            sector_id=self.sector_id,
            execution_timestamp=self.execution_timestamp,
            camera_results=camera_results_dict,
            water_demand_results=self.water_demand_results,
            alerts_triggered=self.alerts_triggered,
            camera_passed=camera_passed
        )

        # Save reports in multiple formats
        md_path = self.report_generator.save_report(report_data, format=ReportFormat.MARKDOWN)
        json_path = self.report_generator.save_report(report_data, format=ReportFormat.JSON)

        self.logger.info(f"Markdown report saved: {md_path}")
        self.logger.info(f"JSON report saved: {json_path}")

        return str(md_path)

    def run_camera_validation(self) -> bool:
        """
        Execute mandatory camera validation before workflow proceeds.

        Returns:
            True if all cameras pass validation, False otherwise
        """
        self.logger.info("Starting mandatory camera validation...")
        self.logger.info(
            f"Validating {len(self.camera_validator.camera_nodes)} camera nodes"
        )

        # Run validation on all cameras
        self.camera_results = self.camera_validator.validate_all_cameras()

        # Generate and log validation report
        report = self.camera_validator.generate_validation_report(self.camera_results)
        self.logger.info("Camera validation completed")
        print(report)

        # Check if all cameras passed
        if self.camera_validator.all_cameras_pass(self.camera_results):
            self.logger.info("All camera checks PASSED - proceeding with workflow")
            return True
        else:
            # Log failures
            failed = self.camera_validator.get_failed_cameras(self.camera_results)
            for result in failed:
                self.logger.error(
                    f"Camera {result.camera_id} FAILED: {result.message}"
                )

            self.logger.error(
                f"Camera validation FAILED - {len(failed)} camera(s) failed. "
                "Workflow HALTED."
            )
            return False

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

        Workflow sequence:
        1. Camera validation (mandatory gate - halts if failed)
        2. Sensor reading acquisition
        3. Water demand calculation
        4. Alert processing
        5. Report generation

        Returns:
            Exit code:
            - 0: Success, all checks passed
            - 1: Critical water demand alert
            - 2: Workflow execution error
            - 3: Camera validation failed (workflow halted)
        """
        try:
            self.logger.info(f"Starting daily check for sector {self.sector_id}")

            # Step 1: MANDATORY Camera Validation
            if not self.skip_camera_validation:
                camera_ok = self.run_camera_validation()
                if not camera_ok:
                    self.logger.error(
                        "Workflow terminated due to camera validation failure"
                    )
                    # Generate report even on failure
                    self.water_demand_results = {}
                    self.generate_workflow_report()
                    return self.EXIT_CAMERA_VALIDATION_FAILED
            else:
                self.logger.info("Camera validation SKIPPED (debug mode)")

            # Step 2: Get sensor readings
            readings = self.get_sensor_readings()
            self.logger.info(
                f"Sensor readings received: "
                f"soil_moisture={readings['soil_moisture_depletion']:.2f} mm/day, "
                f"temp={readings['ambient_temperature']:.2f} °C"
            )

            # Step 3: Run water demand calculation
            result = self.run_water_demand_check(readings)
            self.water_demand_results = result
            self.logger.info(
                f"Water demand calculated: {result['water_demand']:.2f} units"
            )

            # Step 4: Process any triggered alerts
            self.process_alerts(result)

            # Step 5: Generate and log console report
            console_report = self.generate_report(readings, result)
            self.logger.info("Daily check completed")
            print(console_report)

            # Step 6: Generate and save comprehensive report
            report_path = self.generate_workflow_report()
            self.logger.info(f"Comprehensive report saved: {report_path}")

            # Return appropriate exit code
            if self.alerts_triggered:
                has_critical = any(
                    a['level'] == 'CRITICAL' for a in self.alerts_triggered
                )
                return self.EXIT_CRITICAL_ALERT if has_critical else self.EXIT_SUCCESS
            return self.EXIT_SUCCESS

        except Exception as e:
            self.logger.error(f"Workflow execution failed: {str(e)}")
            return self.EXIT_EXECUTION_ERROR


def main():
    """Main entry point for the workflow."""
    workflow = NWIrrigationDailyCheck(sector_id="NW-001")
    exit_code = workflow.execute()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
