"""
North-West Sector Irrigation Management System
Reporting Module

Generates comprehensive summary reports after workflow execution.
Includes water demand calculations, camera validation status, and alerts.
"""

from enum import Enum
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import json


class SystemStatus(Enum):
    """Overall system status levels."""
    OPERATIONAL = 0
    DEGRADED = 1
    CRITICAL = 2
    OFFLINE = 3


class ReportFormat(Enum):
    """Supported report output formats."""
    MARKDOWN = "md"
    JSON = "json"
    TEXT = "txt"


@dataclass
class ReportData:
    """Container for report data."""
    execution_timestamp: datetime
    sector_id: str = ""
    water_demand_results: Dict[str, Any] = field(default_factory=dict)
    camera_validation_results: List[Dict[str, Any]] = field(default_factory=list)
    alerts_triggered: List[Dict[str, Any]] = field(default_factory=list)
    system_status: SystemStatus = SystemStatus.OPERATIONAL
    report_path: str = ""


class ReportGenerator:
    """
    Generates comprehensive irrigation workflow reports.

    Creates reports in multiple formats (Markdown, JSON, Text)
    with water demand calculations, camera validation status,
    and alert information.
    """

    def __init__(self, output_dir: str = ""):
        """
        Initialize report generator.

        Args:
            output_dir: Directory to save reports. Defaults to workspace reports/.
        """
        if output_dir:
            self.output_dir = Path(output_dir)
        else:
            # Default to workspace reports directory
            self.output_dir = Path(__file__).parent.parent / "reports"

    def ensure_output_directory(self):
        """Create output directory if it doesn't exist."""
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_markdown_report(self, data: ReportData) -> str:
        """
        Generate a Markdown-formatted report.

        Args:
            data: ReportData container with all report information

        Returns:
            Formatted Markdown report string
        """
        lines = [
            "# North-West Sector Irrigation - Daily Report",
            "",
            "## Execution Summary",
            "",
            f"**Date & Time:** {data.execution_timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Sector ID:** {data.sector_id}",
            f"**System Status:** {data.system_status.name}",
            "",
            "---",
            "",
        ]

        # Water Demand Section
        lines.extend(self._generate_water_demand_section(data))

        # Camera Validation Section
        lines.extend(self._generate_camera_section(data))

        # Alerts Section
        lines.extend(self._generate_alerts_section(data))

        # Overall Status Section
        lines.extend(self._generate_status_section(data))

        # Footer
        lines.extend([
            "",
            "---",
            "",
            f"*Report generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*",
            f"*North-West Sector Irrigation Management System*",
        ])

        return "\n".join(lines)

    def _generate_water_demand_section(self, data: ReportData) -> List[str]:
        """Generate water demand results section."""
        lines = [
            "## Water Demand Calculation Results",
            "",
        ]

        if not data.water_demand_results:
            lines.append("*No water demand data available*")
            lines.append("")
            return lines

        results = data.water_demand_results

        lines.extend([
            "| Parameter | Value |",
            "|-----------|-------|",
            f"| Water Demand | {results.get('water_demand', 'N/A'):.2f} units |",
            f"| Soil Moisture Depletion | {results.get('soil_moisture_depletion', 'N/A'):.2f} mm/day |",
            f"| Ambient Temperature | {results.get('ambient_temperature', 'N/A'):.2f} °C |",
            f"| Alert Triggered | {'Yes' if results.get('alert_triggered') else 'No'} |",
        ])

        if results.get('alert_triggered'):
            lines.extend([
                "",
                f"**Alert Type:** {results.get('alert_type', 'N/A')}",
                f"**Alert Level:** {results.get('alert_level', 'N/A')}",
            ])

        lines.append("")
        return lines

    def _generate_camera_section(self, data: ReportData) -> List[str]:
        """Generate camera validation results section."""
        lines = [
            "## Camera Validation Results",
            "",
        ]

        if not data.camera_validation_results:
            lines.append("*No camera validation data available*")
            lines.append("")
            return lines

        # Summary
        total = len(data.camera_validation_results)
        passed = sum(1 for r in data.camera_validation_results if r.get('status') == 'PASS')
        failed = total - passed

        lines.extend([
            f"**Total Cameras:** {total}",
            f"**Passed:** {passed}",
            f"**Failed:** {failed}",
            "",
            "| Camera ID | Status | Frame Quality | Details |",
            "|-----------|--------|---------------|---------|",
        ])

        for result in data.camera_validation_results:
            camera_id = result.get('camera_id', 'Unknown')
            status = result.get('status', 'UNKNOWN')
            quality = result.get('frame_quality', 0.0)
            details = result.get('message', 'OK') if status != 'PASS' else 'OK'

            status_icon = "✓" if status == 'PASS' else "✗"
            quality_str = f"{quality:.2f}" if quality > 0 else "N/A"

            lines.append(f"| {camera_id} | {status_icon} {status} | {quality_str} | {details} |")

        lines.append("")
        return lines

    def _generate_alerts_section(self, data: ReportData) -> List[str]:
        """Generate alerts section."""
        lines = [
            "## Alert Status",
            "",
        ]

        if not data.alerts_triggered:
            lines.extend([
                "**Status:** NORMAL",
                "",
                "*No alerts triggered during this execution.*",
            ])
            lines.append("")
            return lines

        lines.extend([
            f"**Status:** {len(data.alerts_triggered)} ALERT(S) TRIGGERED",
            "",
            "| Type | Level | Message |",
            "|------|-------|---------|",
        ])

        for alert in data.alerts_triggered:
            alert_type = alert.get('type', 'Unknown')
            level = alert.get('level', 'Unknown')
            message = alert.get('message', 'No message')

            # Truncate long messages
            if len(message) > 60:
                message = message[:57] + "..."

            lines.append(f"| {alert_type} | {level} | {message} |")

        lines.append("")
        return lines

    def _generate_status_section(self, data: ReportData) -> List[str]:
        """Generate overall system status section."""
        lines = [
            "## Overall System Status",
            "",
        ]

        status_descriptions = {
            SystemStatus.OPERATIONAL: (
                "✓ All systems operational. Camera validation passed and "
                "no critical water demand alerts."
            ),
            SystemStatus.DEGRADED: (
                "⚠ System degraded. Water demand alerts triggered. "
                "Review alert details and take appropriate action."
            ),
            SystemStatus.CRITICAL: (
                "✗ CRITICAL - System requires immediate attention. "
                "Camera validation failed or critical water demand alert triggered."
            ),
            SystemStatus.OFFLINE: (
                "✗ System offline. Workflow execution failed."
            ),
        }

        description = status_descriptions.get(
            data.system_status,
            "Unknown system status"
        )

        lines.extend([
            f"**{data.system_status.name}**",
            "",
            description,
            "",
        ])

        return lines

    def generate_json_report(self, data: ReportData) -> str:
        """
        Generate a JSON-formatted report.

        Args:
            data: ReportData container

        Returns:
            JSON string
        """
        report_dict = {
            'execution_timestamp': data.execution_timestamp.isoformat(),
            'sector_id': data.sector_id,
            'system_status': data.system_status.name,
            'water_demand_results': data.water_demand_results,
            'camera_validation_results': data.camera_validation_results,
            'alerts_triggered': data.alerts_triggered,
        }

        return json.dumps(report_dict, indent=2, default=str)

    def generate_text_report(self, data: ReportData) -> str:
        """
        Generate a plain text report.

        Args:
            data: ReportData container

        Returns:
            Plain text report string
        """
        lines = [
            "=" * 60,
            "NORTH-WEST SECTOR IRRIGATION - DAILY REPORT",
            "=" * 60,
            "",
            f"Date & Time: {data.execution_timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"Sector ID: {data.sector_id}",
            f"System Status: {data.system_status.name}",
            "",
            "-" * 60,
            "WATER DEMAND RESULTS",
            "-" * 60,
        ]

        if data.water_demand_results:
            results = data.water_demand_results
            lines.extend([
                f"  Water Demand: {results.get('water_demand', 'N/A'):.2f} units",
                f"  Soil Moisture: {results.get('soil_moisture_depletion', 'N/A'):.2f} mm/day",
                f"  Temperature: {results.get('ambient_temperature', 'N/A'):.2f} °C",
                f"  Alert: {'YES' if results.get('alert_triggered') else 'NO'}",
            ])
        else:
            lines.append("  No data available")

        lines.extend([
            "",
            "-" * 60,
            "CAMERA VALIDATION",
            "-" * 60,
        ])

        if data.camera_validation_results:
            for result in data.camera_validation_results:
                status = "PASS" if result.get('status') == 'PASS' else "FAIL"
                lines.append(f"  [{status}] {result.get('camera_id', 'Unknown')}")
        else:
            lines.append("  No data available")

        lines.extend([
            "",
            "-" * 60,
            "ALERTS",
            "-" * 60,
        ])

        if data.alerts_triggered:
            for alert in data.alerts_triggered:
                lines.append(
                    f"  [{alert.get('level', 'Unknown')}] "
                    f"{alert.get('type', 'Unknown')}: "
                    f"{alert.get('message', 'No message')}"
                )
        else:
            lines.append("  No alerts triggered")

        lines.extend([
            "",
            "=" * 60,
            f"Report generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "=" * 60,
        ])

        return "\n".join(lines)

    def generate_report_filename(
        self,
        sector_id: str,
        timestamp: datetime,
        extension: str
    ) -> str:
        """
        Generate a report filename.

        Args:
            sector_id: Sector identifier
            timestamp: Execution timestamp
            extension: File extension

        Returns:
            Filename string
        """
        date_str = timestamp.strftime('%Y%m%d')
        time_str = timestamp.strftime('%H%M%S')
        return f"{sector_id}_daily_report_{date_str}_{time_str}.{extension}"

    def save_report(
        self,
        data: ReportData,
        format: ReportFormat = ReportFormat.MARKDOWN
    ) -> Path:
        """
        Save report to file.

        Args:
            data: ReportData container
            format: Output format (default: Markdown)

        Returns:
            Path to saved report file
        """
        self.ensure_output_directory()

        # Generate report content
        if format == ReportFormat.MARKDOWN:
            content = self.generate_markdown_report(data)
        elif format == ReportFormat.JSON:
            content = self.generate_json_report(data)
        elif format == ReportFormat.TEXT:
            content = self.generate_text_report(data)
        else:
            raise ValueError(f"Unsupported format: {format}")

        # Generate filename
        filename = self.generate_report_filename(
            data.sector_id,
            data.execution_timestamp,
            format.value
        )

        # Save file
        file_path = self.output_dir / filename
        with open(file_path, 'w') as f:
            f.write(content)

        data.report_path = str(file_path)
        return file_path

    def determine_system_status(
        self,
        camera_passed: bool,
        water_demand_alert: bool,
        critical_alert: bool
    ) -> SystemStatus:
        """
        Determine overall system status based on check results.

        Args:
            camera_passed: True if all cameras passed validation
            water_demand_alert: True if water demand alert triggered
            critical_alert: True if critical-level alert triggered

        Returns:
            SystemStatus enum value
        """
        if not camera_passed:
            return SystemStatus.CRITICAL

        if critical_alert:
            return SystemStatus.CRITICAL

        if water_demand_alert:
            return SystemStatus.DEGRADED

        return SystemStatus.OPERATIONAL

    def create_report_from_workflow(
        self,
        sector_id: str,
        execution_timestamp: datetime,
        camera_results: List[Dict[str, Any]],
        water_demand_results: Dict[str, Any],
        alerts_triggered: List[Dict[str, Any]],
        camera_passed: bool
    ) -> ReportData:
        """
        Create ReportData from workflow execution results.

        Args:
            sector_id: Sector identifier
            execution_timestamp: Workflow execution timestamp
            camera_results: List of camera validation results
            water_demand_results: Water demand calculation results
            alerts_triggered: List of triggered alerts
            camera_passed: True if all cameras passed

        Returns:
            ReportData container
        """
        # Determine system status
        critical_alert = any(
            a.get('level') == 'CRITICAL' for a in alerts_triggered
        )
        water_demand_alert = water_demand_results.get('alert_triggered', False)

        system_status = self.determine_system_status(
            camera_passed=camera_passed,
            water_demand_alert=water_demand_alert,
            critical_alert=critical_alert
        )

        return ReportData(
            execution_timestamp=execution_timestamp,
            sector_id=sector_id,
            water_demand_results=water_demand_results,
            camera_validation_results=camera_results,
            alerts_triggered=alerts_triggered,
            system_status=system_status
        )
