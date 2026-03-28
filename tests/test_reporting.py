"""
Unit tests for Reporting Module
North-West Sector Irrigation Management System

Tests verify report generation, formatting, and file output.
"""

import pytest
from datetime import datetime
from pathlib import Path
import sys
import json

# Add src directory to path
project_root = Path(__file__).parent.parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from reporting import (
    ReportData,
    ReportGenerator,
    ReportFormat,
    SystemStatus
)


class TestSystemStatus:
    """Test system status enumeration."""

    def test_status_levels_exist(self):
        """Verify all status levels are defined."""
        assert hasattr(SystemStatus, 'OPERATIONAL')
        assert hasattr(SystemStatus, 'DEGRADED')
        assert hasattr(SystemStatus, 'CRITICAL')
        assert hasattr(SystemStatus, 'OFFLINE')

    def test_status_ordering(self):
        """Verify status levels have proper severity ordering."""
        assert SystemStatus.OPERATIONAL.value < SystemStatus.DEGRADED.value
        assert SystemStatus.DEGRADED.value < SystemStatus.CRITICAL.value
        assert SystemStatus.CRITICAL.value < SystemStatus.OFFLINE.value


class TestReportData:
    """Test report data container."""

    def test_data_created_with_execution_timestamp(self):
        """Verify data stores execution timestamp."""
        timestamp = datetime(2026, 3, 28, 5, 0, 0)
        data = ReportData(execution_timestamp=timestamp)
        assert data.execution_timestamp == timestamp

    def test_data_has_sector_id(self):
        """Verify data stores sector ID."""
        data = ReportData(
            execution_timestamp=datetime.now(),
            sector_id="NW-001"
        )
        assert data.sector_id == "NW-001"

    def test_data_has_default_sector_id(self):
        """Verify default sector ID is empty string."""
        data = ReportData(execution_timestamp=datetime.now())
        assert data.sector_id == ""

    def test_data_has_water_demand_results(self):
        """Verify data stores water demand results."""
        water_results = {
            'water_demand': 7.5,
            'alert_triggered': False,
            'soil_moisture_depletion': 5.0,
            'ambient_temperature': 25.0
        }
        data = ReportData(
            execution_timestamp=datetime.now(),
            water_demand_results=water_results
        )
        assert data.water_demand_results == water_results

    def test_data_has_camera_validation_results(self):
        """Verify data stores camera validation results."""
        camera_results = [
            {'camera_id': 'CAM-001', 'status': 'PASS'},
            {'camera_id': 'CAM-002', 'status': 'PASS'}
        ]
        data = ReportData(
            execution_timestamp=datetime.now(),
            camera_validation_results=camera_results
        )
        assert data.camera_validation_results == camera_results

    def test_data_has_alerts(self):
        """Verify data stores triggered alerts."""
        alerts = [
            {'type': 'SOIL_MOISTURE', 'level': 'WARNING', 'message': 'Test'}
        ]
        data = ReportData(
            execution_timestamp=datetime.now(),
            alerts_triggered=alerts
        )
        assert data.alerts_triggered == alerts

    def test_data_has_system_status(self):
        """Verify data stores system status."""
        data = ReportData(
            execution_timestamp=datetime.now(),
            system_status=SystemStatus.OPERATIONAL
        )
        assert data.system_status == SystemStatus.OPERATIONAL

    def test_data_default_system_status(self):
        """Verify default system status is OPERATIONAL."""
        data = ReportData(execution_timestamp=datetime.now())
        assert data.system_status == SystemStatus.OPERATIONAL

    def test_data_has_report_path(self):
        """Verify data stores report file path."""
        data = ReportData(
            execution_timestamp=datetime.now(),
            report_path="/path/to/report.md"
        )
        assert data.report_path == "/path/to/report.md"


class TestReportFormat:
    """Test report format enumeration."""

    def test_format_types_exist(self):
        """Verify all format types are defined."""
        assert hasattr(ReportFormat, 'MARKDOWN')
        assert hasattr(ReportFormat, 'JSON')
        assert hasattr(ReportFormat, 'TEXT')


class TestReportGenerator:
    """Test report generator functionality."""

    def test_generator_created_with_output_dir(self):
        """Verify generator stores output directory."""
        generator = ReportGenerator(output_dir="/tmp/reports")
        assert generator.output_dir == Path("/tmp/reports")

    def test_generator_has_default_output_dir(self):
        """Verify default output directory is workspace reports."""
        generator = ReportGenerator()
        assert "reports" in str(generator.output_dir)

    def test_generator_creates_output_directory(self):
        """Verify generator creates output directory if it doesn't exist."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir) / "new_reports"
            assert not output_dir.exists()
            
            generator = ReportGenerator(output_dir=str(output_dir))
            generator.ensure_output_directory()
            
            assert output_dir.exists()

    def test_generate_markdown_report_basic(self):
        """Verify markdown report generation with basic data."""
        generator = ReportGenerator()
        data = ReportData(
            execution_timestamp=datetime(2026, 3, 28, 5, 0, 0),
            sector_id="NW-001",
            system_status=SystemStatus.OPERATIONAL
        )
        
        report = generator.generate_markdown_report(data)
        
        assert "# North-West Sector Irrigation" in report
        assert "NW-001" in report
        assert "2026-03-28" in report
        assert "OPERATIONAL" in report

    def test_generate_markdown_report_includes_water_demand(self):
        """Verify markdown report includes water demand results."""
        generator = ReportGenerator()
        data = ReportData(
            execution_timestamp=datetime.now(),
            sector_id="NW-001",
            water_demand_results={
                'water_demand': 7.5,
                'soil_moisture_depletion': 5.0,
                'ambient_temperature': 25.0,
                'alert_triggered': False
            },
            system_status=SystemStatus.OPERATIONAL
        )
        
        report = generator.generate_markdown_report(data)
        
        assert "Water Demand" in report or "water_demand" in report.lower()
        assert "7.5" in report
        assert "5.0" in report
        assert "25.0" in report

    def test_generate_markdown_report_includes_camera_status(self):
        """Verify markdown report includes camera validation results."""
        generator = ReportGenerator()
        data = ReportData(
            execution_timestamp=datetime.now(),
            sector_id="NW-001",
            camera_validation_results=[
                {'camera_id': 'NW-CAM-001', 'status': 'PASS', 'frame_quality': 0.92},
                {'camera_id': 'NW-CAM-002', 'status': 'PASS', 'frame_quality': 0.88}
            ],
            system_status=SystemStatus.OPERATIONAL
        )
        
        report = generator.generate_markdown_report(data)
        
        assert "Camera" in report or "camera" in report.lower()
        assert "NW-CAM-001" in report
        assert "NW-CAM-002" in report
        assert "PASS" in report

    def test_generate_markdown_report_includes_alerts(self):
        """Verify markdown report includes triggered alerts."""
        generator = ReportGenerator()
        data = ReportData(
            execution_timestamp=datetime.now(),
            sector_id="NW-001",
            alerts_triggered=[
                {
                    'type': 'SOIL_MOISTURE',
                    'level': 'WARNING',
                    'message': 'Soil moisture threshold exceeded'
                }
            ],
            system_status=SystemStatus.DEGRADED
        )
        
        report = generator.generate_markdown_report(data)
        
        assert "Alert" in report or "alert" in report.lower()
        assert "SOIL_MOISTURE" in report
        assert "WARNING" in report

    def test_generate_markdown_report_no_alerts(self):
        """Verify markdown report shows normal status when no alerts."""
        generator = ReportGenerator()
        data = ReportData(
            execution_timestamp=datetime.now(),
            sector_id="NW-001",
            alerts_triggered=[],
            system_status=SystemStatus.OPERATIONAL
        )
        
        report = generator.generate_markdown_report(data)
        
        assert "NORMAL" in report or "No alerts" in report

    def test_generate_json_report_basic(self):
        """Verify JSON report generation."""
        generator = ReportGenerator()
        data = ReportData(
            execution_timestamp=datetime(2026, 3, 28, 5, 0, 0),
            sector_id="NW-001",
            system_status=SystemStatus.OPERATIONAL
        )
        
        report_json = generator.generate_json_report(data)
        report_data = json.loads(report_json)
        
        assert report_data['sector_id'] == "NW-001"
        assert "2026-03-28" in report_data['execution_timestamp']
        assert report_data['system_status'] == "OPERATIONAL"

    def test_generate_json_report_serializes_all_fields(self):
        """Verify JSON report includes all required fields."""
        generator = ReportGenerator()
        data = ReportData(
            execution_timestamp=datetime.now(),
            sector_id="NW-001",
            water_demand_results={'water_demand': 7.5},
            camera_validation_results=[{'camera_id': 'CAM-001', 'status': 'PASS'}],
            alerts_triggered=[],
            system_status=SystemStatus.OPERATIONAL
        )
        
        report_json = generator.generate_json_report(data)
        report_data = json.loads(report_json)
        
        assert 'execution_timestamp' in report_data
        assert 'sector_id' in report_data
        assert 'water_demand_results' in report_data
        assert 'camera_validation_results' in report_data
        assert 'alerts_triggered' in report_data
        assert 'system_status' in report_data

    def test_generate_text_report_basic(self):
        """Verify plain text report generation."""
        generator = ReportGenerator()
        data = ReportData(
            execution_timestamp=datetime(2026, 3, 28, 5, 0, 0),
            sector_id="NW-001",
            system_status=SystemStatus.OPERATIONAL
        )
        
        report = generator.generate_text_report(data)
        
        assert "NORTH-WEST SECTOR" in report
        assert "NW-001" in report
        assert "2026-03-28" in report

    def test_save_report_markdown(self, tmp_path):
        """Verify markdown report is saved to file."""
        generator = ReportGenerator(output_dir=str(tmp_path))
        data = ReportData(
            execution_timestamp=datetime(2026, 3, 28, 5, 0, 0),
            sector_id="NW-001",
            system_status=SystemStatus.OPERATIONAL
        )
        
        file_path = generator.save_report(data, format=ReportFormat.MARKDOWN)
        
        assert file_path.exists()
        assert file_path.suffix == ".md"
        assert "NW-001" in file_path.name

    def test_save_report_json(self, tmp_path):
        """Verify JSON report is saved to file."""
        generator = ReportGenerator(output_dir=str(tmp_path))
        data = ReportData(
            execution_timestamp=datetime(2026, 3, 28, 5, 0, 0),
            sector_id="NW-001",
            system_status=SystemStatus.OPERATIONAL
        )
        
        file_path = generator.save_report(data, format=ReportFormat.JSON)
        
        assert file_path.exists()
        assert file_path.suffix == ".json"
        
        # Verify valid JSON
        with open(file_path) as f:
            json.load(f)

    def test_save_report_text(self, tmp_path):
        """Verify text report is saved to file."""
        generator = ReportGenerator(output_dir=str(tmp_path))
        data = ReportData(
            execution_timestamp=datetime(2026, 3, 28, 5, 0, 0),
            sector_id="NW-001",
            system_status=SystemStatus.OPERATIONAL
        )
        
        file_path = generator.save_report(data, format=ReportFormat.TEXT)
        
        assert file_path.exists()
        assert file_path.suffix == ".txt"

    def test_save_report_creates_directory(self, tmp_path):
        """Verify save_report creates directory if needed."""
        nested_dir = tmp_path / "nested" / "reports"
        generator = ReportGenerator(output_dir=str(nested_dir))
        data = ReportData(
            execution_timestamp=datetime.now(),
            sector_id="NW-001",
            system_status=SystemStatus.OPERATIONAL
        )
        
        file_path = generator.save_report(data)
        
        assert file_path.exists()
        assert nested_dir.exists()

    def test_generate_report_filename(self):
        """Verify report filename generation."""
        generator = ReportGenerator()
        timestamp = datetime(2026, 3, 28, 5, 30, 45)
        
        filename = generator.generate_report_filename("NW-001", timestamp, "md")
        
        assert "NW-001" in filename
        assert "20260328" in filename
        assert "053045" in filename
        assert filename.endswith(".md")

    def test_determine_system_status_all_pass(self):
        """Verify system status is OPERATIONAL when all checks pass."""
        generator = ReportGenerator()
        
        status = generator.determine_system_status(
            camera_passed=True,
            water_demand_alert=False,
            critical_alert=False
        )
        
        assert status == SystemStatus.OPERATIONAL

    def test_determine_system_status_camera_fail(self):
        """Verify system status is CRITICAL when camera validation fails."""
        generator = ReportGenerator()
        
        status = generator.determine_system_status(
            camera_passed=False,
            water_demand_alert=False,
            critical_alert=False
        )
        
        assert status == SystemStatus.CRITICAL

    def test_determine_system_status_water_alert(self):
        """Verify system status is DEGRADED when water alert triggered."""
        generator = ReportGenerator()
        
        status = generator.determine_system_status(
            camera_passed=True,
            water_demand_alert=True,
            critical_alert=False
        )
        
        assert status == SystemStatus.DEGRADED

    def test_determine_system_status_critical_alert(self):
        """Verify system status is CRITICAL when critical alert triggered."""
        generator = ReportGenerator()
        
        status = generator.determine_system_status(
            camera_passed=True,
            water_demand_alert=True,
            critical_alert=True
        )
        
        assert status == SystemStatus.CRITICAL


class TestReportGeneratorIntegration:
    """Integration tests for report generation."""

    def test_full_report_generation_workflow(self, tmp_path):
        """Verify complete report generation workflow."""
        generator = ReportGenerator(output_dir=str(tmp_path))
        
        data = ReportData(
            execution_timestamp=datetime(2026, 3, 28, 5, 0, 0),
            sector_id="NW-001",
            water_demand_results={
                'water_demand': 7.5,
                'soil_moisture_depletion': 5.0,
                'ambient_temperature': 25.0,
                'alert_triggered': False
            },
            camera_validation_results=[
                {'camera_id': 'NW-CAM-001', 'status': 'PASS', 'frame_quality': 0.92},
                {'camera_id': 'NW-CAM-002', 'status': 'PASS', 'frame_quality': 0.88}
            ],
            alerts_triggered=[],
            system_status=SystemStatus.OPERATIONAL
        )
        
        # Generate and save markdown report
        md_path = generator.save_report(data, format=ReportFormat.MARKDOWN)
        
        # Generate and save JSON report
        json_path = generator.save_report(data, format=ReportFormat.JSON)
        
        assert md_path.exists()
        assert json_path.exists()
        assert md_path.suffix == ".md"
        assert json_path.suffix == ".json"

    def test_report_with_all_components(self, tmp_path):
        """Verify report with all components populated."""
        generator = ReportGenerator(output_dir=str(tmp_path))
        
        data = ReportData(
            execution_timestamp=datetime(2026, 3, 28, 5, 0, 0),
            sector_id="NW-001",
            water_demand_results={
                'water_demand': 12.5,
                'soil_moisture_depletion': 10.0,
                'ambient_temperature': 35.0,
                'alert_triggered': True,
                'alert_type': 'SOIL_MOISTURE',
                'alert_level': 'WARNING'
            },
            camera_validation_results=[
                {'camera_id': 'NW-CAM-001', 'status': 'PASS'},
                {'camera_id': 'NW-CAM-002', 'status': 'FAIL', 'message': 'Timeout'}
            ],
            alerts_triggered=[
                {'type': 'SOIL_MOISTURE', 'level': 'WARNING', 'message': 'Test'}
            ],
            system_status=SystemStatus.DEGRADED
        )
        
        report = generator.generate_markdown_report(data)
        
        # Should contain all sections
        assert "Water Demand" in report or "water" in report.lower()
        assert "Camera" in report or "camera" in report.lower()
        assert "Alert" in report or "alert" in report.lower()
        assert "DEGRADED" in report
