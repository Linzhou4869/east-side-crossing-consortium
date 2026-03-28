"""
Unit tests for the NW Irrigation Daily Check workflow.
"""

import pytest
import sys
from pathlib import Path
from datetime import datetime
from unittest.mock import patch, MagicMock

# Add src directory to path
project_root = Path(__file__).parent.parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from workflows.nw_irrigation_daily_check import (
    IrrigationWorkflowLogger,
    NWIrrigationDailyCheck
)


class TestIrrigationWorkflowLogger:
    """Test workflow logger functionality."""

    def test_logger_initializes_with_prefix(self):
        """Verify logger stores log prefix."""
        logger = IrrigationWorkflowLogger(log_prefix="TEST-PREFIX")
        assert logger.log_prefix == "TEST-PREFIX"

    def test_logger_default_prefix(self):
        """Verify default log prefix is NW-IRRIGATION."""
        logger = IrrigationWorkflowLogger()
        assert logger.log_prefix == "NW-IRRIGATION"

    def test_format_timestamp_returns_valid_format(self):
        """Verify timestamp format is valid."""
        logger = IrrigationWorkflowLogger()
        timestamp = logger._format_timestamp()
        # Should match format: YYYY-MM-DD HH:MM:SS
        assert len(timestamp) == 19
        assert timestamp[4] == '-'
        assert timestamp[7] == '-'
        assert timestamp[10] == ' '
        assert timestamp[13] == ':'
        assert timestamp[16] == ':'


class TestNWIrrigationDailyCheck:
    """Test daily check workflow functionality."""

    def test_workflow_initializes_with_sector_id(self):
        """Verify workflow stores sector ID."""
        workflow = NWIrrigationDailyCheck(sector_id="NW-002")
        assert workflow.sector_id == "NW-002"

    def test_workflow_default_sector_id(self):
        """Verify default sector ID is NW-001."""
        workflow = NWIrrigationDailyCheck()
        assert workflow.sector_id == "NW-001"

    def test_workflow_has_calculator(self):
        """Verify workflow initializes water demand calculator."""
        workflow = NWIrrigationDailyCheck(sector_id="NW-001")
        assert workflow.calculator is not None
        assert workflow.calculator.sector_id == "NW-001"

    def test_workflow_has_logger(self):
        """Verify workflow initializes logger."""
        workflow = NWIrrigationDailyCheck()
        assert workflow.logger is not None

    def test_get_sensor_readings_returns_dict(self):
        """Verify sensor readings returns dictionary with required keys."""
        workflow = NWIrrigationDailyCheck()
        readings = workflow.get_sensor_readings()
        assert 'soil_moisture_depletion' in readings
        assert 'ambient_temperature' in readings
        assert 'sensor_timestamp' in readings
        assert 'sensor_status' in readings

    def test_get_sensor_readings_values_are_numeric(self):
        """Verify sensor readings are numeric values."""
        workflow = NWIrrigationDailyCheck()
        readings = workflow.get_sensor_readings()
        assert isinstance(readings['soil_moisture_depletion'], (int, float))
        assert isinstance(readings['ambient_temperature'], (int, float))

    def test_run_water_demand_check_returns_result(self):
        """Verify water demand check returns calculation result."""
        workflow = NWIrrigationDailyCheck()
        readings = {
            'soil_moisture_depletion': 5.0,
            'ambient_temperature': 25.0
        }
        result = workflow.run_water_demand_check(readings)
        assert 'water_demand' in result
        assert 'alert_triggered' in result
        assert 'sector_id' in result

    def test_run_water_demand_check_passes_correct_values(self):
        """Verify readings are passed correctly to calculator."""
        workflow = NWIrrigationDailyCheck()
        readings = {
            'soil_moisture_depletion': 10.0,
            'ambient_temperature': 35.0
        }
        result = workflow.run_water_demand_check(readings)
        assert result['soil_moisture_depletion'] == 10.0
        assert result['ambient_temperature'] == 35.0

    def test_process_alerts_empty_when_no_alert(self):
        """Verify no alerts added when alert not triggered."""
        workflow = NWIrrigationDailyCheck()
        result = {
            'alert_triggered': False,
            'alert_type': None,
            'alert_level': None,
            'soil_moisture_depletion': 5.0,
            'ambient_temperature': 25.0
        }
        workflow.process_alerts(result)
        assert len(workflow.alerts_triggered) == 0

    def test_process_alerts_adds_soil_moisture_alert(self):
        """Verify soil moisture alert is added when triggered."""
        workflow = NWIrrigationDailyCheck()
        result = {
            'alert_triggered': True,
            'alert_type': 'SOIL_MOISTURE',
            'alert_level': MagicMock(name='WARNING'),
            'soil_moisture_depletion': 10.0,
            'ambient_temperature': 25.0,
            'timestamp': datetime.now()
        }
        result['alert_level'].name = 'WARNING'
        workflow.process_alerts(result)
        assert len(workflow.alerts_triggered) == 1
        assert workflow.alerts_triggered[0]['type'] == 'SOIL_MOISTURE'

    def test_process_alerts_adds_temperature_alert(self):
        """Verify temperature alert is added when triggered."""
        workflow = NWIrrigationDailyCheck()
        result = {
            'alert_triggered': True,
            'alert_type': 'TEMPERATURE',
            'alert_level': MagicMock(name='WARNING'),
            'soil_moisture_depletion': 5.0,
            'ambient_temperature': 40.0,
            'timestamp': datetime.now()
        }
        result['alert_level'].name = 'WARNING'
        workflow.process_alerts(result)
        assert len(workflow.alerts_triggered) == 1
        assert workflow.alerts_triggered[0]['type'] == 'TEMPERATURE'

    def test_generate_report_contains_sector_id(self):
        """Verify report includes sector ID."""
        workflow = NWIrrigationDailyCheck(sector_id="NW-003")
        readings = {'soil_moisture_depletion': 5.0, 'ambient_temperature': 25.0, 'sensor_status': 'OK'}
        result = {
            'water_demand': 5.0,
            'alert_triggered': False,
            'timestamp': datetime.now()
        }
        report = workflow.generate_report(readings, result)
        assert "NW-003" in report

    def test_generate_report_contains_readings(self):
        """Verify report includes sensor readings."""
        workflow = NWIrrigationDailyCheck()
        readings = {'soil_moisture_depletion': 7.5, 'ambient_temperature': 32.0, 'sensor_status': 'OK'}
        result = {
            'water_demand': 8.0,
            'alert_triggered': False,
            'timestamp': datetime.now()
        }
        report = workflow.generate_report(readings, result)
        assert "7.50" in report  # soil moisture
        assert "32.00" in report  # temperature

    def test_generate_report_shows_alert_status(self):
        """Verify report shows alert status."""
        workflow = NWIrrigationDailyCheck()
        readings = {'soil_moisture_depletion': 5.0, 'ambient_temperature': 25.0, 'sensor_status': 'OK'}
        result_normal = {
            'water_demand': 5.0,
            'alert_triggered': False,
            'timestamp': datetime.now()
        }
        result_alert = {
            'water_demand': 12.0,
            'alert_triggered': True,
            'alert_type': 'SOIL_MOISTURE',
            'alert_level': MagicMock(name='WARNING'),
            'timestamp': datetime.now()
        }
        result_alert['alert_level'].name = 'WARNING'

        report_normal = workflow.generate_report(readings, result_normal)
        assert "NORMAL" in report_normal

        workflow.alerts_triggered = [{'type': 'SOIL_MOISTURE', 'level': 'WARNING', 'message': 'test'}]
        report_alert = workflow.generate_report(readings, result_alert)
        assert "TRIGGERED" in report_alert

    def test_execute_returns_zero_on_success(self):
        """Verify execute returns 0 on successful completion without critical alerts."""
        workflow = NWIrrigationDailyCheck()
        exit_code = workflow.execute()
        assert exit_code == 0

    def test_execute_logs_start_message(self, capsys):
        """Verify execute logs start message."""
        workflow = NWIrrigationDailyCheck()
        workflow.execute()
        captured = capsys.readouterr()
        assert "Starting daily check" in captured.out

    def test_execute_logs_completion_message(self, capsys):
        """Verify execute logs completion message."""
        workflow = NWIrrigationDailyCheck()
        workflow.execute()
        captured = capsys.readouterr()
        assert "Daily check completed" in captured.out


class TestNWIrrigationDailyCheckWithAlerts:
    """Test workflow behavior when alerts are triggered."""

    def test_execute_with_soil_moisture_alert(self, capsys):
        """Verify workflow handles soil moisture alert."""
        workflow = NWIrrigationDailyCheck()
        # Mock sensor readings to trigger alert
        with patch.object(workflow, 'get_sensor_readings') as mock_readings:
            mock_readings.return_value = {
                'soil_moisture_depletion': 10.0,  # Exceeds 8 mm/day threshold
                'ambient_temperature': 25.0,
                'sensor_timestamp': datetime.now(),
                'sensor_status': 'OK'
            }
            exit_code = workflow.execute()
            captured = capsys.readouterr()
            assert exit_code == 0  # Warning level, not critical
            assert "SOIL_MOISTURE" in captured.out

    def test_execute_with_critical_soil_moisture_alert(self, capsys):
        """Verify workflow handles critical soil moisture alert."""
        workflow = NWIrrigationDailyCheck()
        with patch.object(workflow, 'get_sensor_readings') as mock_readings:
            mock_readings.return_value = {
                'soil_moisture_depletion': 15.0,  # Exceeds 12 mm/day critical threshold
                'ambient_temperature': 25.0,
                'sensor_timestamp': datetime.now(),
                'sensor_status': 'OK'
            }
            exit_code = workflow.execute()
            captured = capsys.readouterr()
            assert exit_code == 1  # Critical alert
            assert "CRITICAL" in captured.out

    def test_execute_with_temperature_alert(self, capsys):
        """Verify workflow handles temperature alert."""
        workflow = NWIrrigationDailyCheck()
        with patch.object(workflow, 'get_sensor_readings') as mock_readings:
            mock_readings.return_value = {
                'soil_moisture_depletion': 5.0,
                'ambient_temperature': 40.0,  # Exceeds 39 °C threshold
                'sensor_timestamp': datetime.now(),
                'sensor_status': 'OK'
            }
            exit_code = workflow.execute()
            captured = capsys.readouterr()
            assert exit_code == 0  # Warning level
            assert "TEMPERATURE" in captured.out

    def test_execute_with_critical_temperature_alert(self, capsys):
        """Verify workflow handles critical temperature alert."""
        workflow = NWIrrigationDailyCheck()
        with patch.object(workflow, 'get_sensor_readings') as mock_readings:
            mock_readings.return_value = {
                'soil_moisture_depletion': 5.0,
                'ambient_temperature': 45.0,  # Exceeds 42 °C critical threshold
                'sensor_timestamp': datetime.now(),
                'sensor_status': 'OK'
            }
            exit_code = workflow.execute()
            captured = capsys.readouterr()
            assert exit_code == 1  # Critical alert
            assert "CRITICAL" in captured.out


class TestNWIrrigationDailyCheckErrorHandling:
    """Test workflow error handling."""

    def test_execute_returns_two_on_sensor_error(self, capsys):
        """Verify execute returns 2 on sensor reading error."""
        workflow = NWIrrigationDailyCheck()
        with patch.object(workflow, 'get_sensor_readings') as mock_readings:
            mock_readings.side_effect = Exception("Sensor connection failed")
            exit_code = workflow.execute()
            captured = capsys.readouterr()
            assert exit_code == 2
            assert "ERROR" in captured.out

    def test_execute_logs_error_message(self, capsys):
        """Verify execute logs error message on failure."""
        workflow = NWIrrigationDailyCheck()
        with patch.object(workflow, 'get_sensor_readings') as mock_readings:
            mock_readings.side_effect = Exception("Test error")
            workflow.execute()
            captured = capsys.readouterr()
            assert "Test error" in captured.out


class TestNWIrrigationDailyCheckCameraValidation:
    """Test camera validation integration in workflow."""

    def test_workflow_has_camera_validator(self):
        """Verify workflow initializes camera validator."""
        workflow = NWIrrigationDailyCheck()
        assert workflow.camera_validator is not None
        assert len(workflow.camera_validator.camera_nodes) > 0

    def test_workflow_has_camera_results(self):
        """Verify workflow has camera results attribute."""
        workflow = NWIrrigationDailyCheck()
        assert workflow.camera_results == []

    def test_workflow_skip_camera_validation_flag(self):
        """Verify skip_camera_validation flag is respected."""
        workflow = NWIrrigationDailyCheck(skip_camera_validation=True)
        assert workflow.skip_camera_validation is True

    def test_run_camera_validation_success(self, capsys):
        """Verify camera validation success path."""
        workflow = NWIrrigationDailyCheck()
        with patch.object(workflow.camera_validator, 'validate_all_cameras') as mock_val:
            with patch.object(workflow.camera_validator, 'all_cameras_pass') as mock_pass:
                with patch.object(workflow.camera_validator, 'generate_validation_report') as mock_report:
                    mock_val.return_value = []
                    mock_pass.return_value = True
                    mock_report.return_value = "Mock report"

                    result = workflow.run_camera_validation()

                    assert result is True
                    assert "Camera validation completed" in capsys.readouterr().out

    def test_run_camera_validation_failure(self, capsys):
        """Verify camera validation failure path."""
        workflow = NWIrrigationDailyCheck()
        with patch.object(workflow.camera_validator, 'validate_all_cameras') as mock_val:
            with patch.object(workflow.camera_validator, 'all_cameras_pass') as mock_pass:
                with patch.object(workflow.camera_validator, 'get_failed_cameras') as mock_failed:
                    with patch.object(workflow.camera_validator, 'generate_validation_report') as mock_report:
                        mock_val.return_value = [
                            MagicMock(camera_id="CAM-001", status=MagicMock(), message="Failed")
                        ]
                        mock_pass.return_value = False
                        mock_failed.return_value = [
                            MagicMock(camera_id="CAM-001", message="Connection failed")
                        ]
                        mock_report.return_value = "Mock report"

                        result = workflow.run_camera_validation()

                        assert result is False
                        captured = capsys.readouterr()
                        assert "FAILED" in captured.out
                        assert "HALTED" in captured.out

    def test_execute_with_camera_validation_failure(self, capsys):
        """Verify execute halts on camera validation failure."""
        workflow = NWIrrigationDailyCheck()
        with patch.object(workflow, 'run_camera_validation') as mock_cam:
            mock_cam.return_value = False

            exit_code = workflow.execute()

            assert exit_code == workflow.EXIT_CAMERA_VALIDATION_FAILED
            assert "Workflow terminated" in capsys.readouterr().out

    def test_execute_with_camera_validation_success(self, capsys):
        """Verify execute proceeds after camera validation success."""
        workflow = NWIrrigationDailyCheck()
        with patch.object(workflow, 'run_camera_validation') as mock_cam:
            with patch.object(workflow, 'get_sensor_readings') as mock_readings:
                mock_cam.return_value = True
                mock_readings.return_value = {
                    'soil_moisture_depletion': 5.0,
                    'ambient_temperature': 25.0,
                    'sensor_timestamp': None,
                    'sensor_status': 'OK'
                }

                exit_code = workflow.execute()

                assert exit_code == workflow.EXIT_SUCCESS
                assert mock_readings.called

    def test_execute_skips_camera_validation_when_flagged(self, capsys):
        """Verify execute skips camera validation when flag is set."""
        workflow = NWIrrigationDailyCheck(skip_camera_validation=True)
        with patch.object(workflow, 'get_sensor_readings') as mock_readings:
            mock_readings.return_value = {
                'soil_moisture_depletion': 5.0,
                'ambient_temperature': 25.0,
                'sensor_timestamp': None,
                'sensor_status': 'OK'
            }

            exit_code = workflow.execute()

            assert exit_code == workflow.EXIT_SUCCESS
            assert "SKIPPED" in capsys.readouterr().out

    def test_exit_code_constants(self):
        """Verify exit code constants are defined correctly."""
        assert NWIrrigationDailyCheck.EXIT_SUCCESS == 0
        assert NWIrrigationDailyCheck.EXIT_CRITICAL_ALERT == 1
        assert NWIrrigationDailyCheck.EXIT_EXECUTION_ERROR == 2
        assert NWIrrigationDailyCheck.EXIT_CAMERA_VALIDATION_FAILED == 3
