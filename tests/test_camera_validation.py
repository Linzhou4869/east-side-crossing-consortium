"""
Unit tests for Camera Validation Module
North-West Sector Irrigation Management System

Tests verify camera connectivity, frame capture, and equipment integrity checks.
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import sys

# Add src directory to path
project_root = Path(__file__).parent.parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from camera_validation import (
    CameraValidationResult,
    ValidationStatus,
    CameraValidator,
    CameraNode,
    ValidationError
)


class TestValidationStatus:
    """Test validation status enumeration."""

    def test_status_levels_exist(self):
        """Verify all status levels are defined."""
        assert hasattr(ValidationStatus, 'PASS')
        assert hasattr(ValidationStatus, 'WARNING')
        assert hasattr(ValidationStatus, 'FAIL')

    def test_status_ordering(self):
        """Verify status levels have proper severity ordering."""
        assert ValidationStatus.PASS.value < ValidationStatus.WARNING.value
        assert ValidationStatus.WARNING.value < ValidationStatus.FAIL.value


class TestCameraValidationResult:
    """Test camera validation result data class."""

    def test_result_created_with_camera_id(self):
        """Verify result stores camera ID."""
        result = CameraValidationResult(camera_id="CAM-001")
        assert result.camera_id == "CAM-001"

    def test_result_has_default_status(self):
        """Verify default status is FAIL (safe default)."""
        result = CameraValidationResult(camera_id="CAM-001")
        assert result.status == ValidationStatus.FAIL

    def test_result_has_timestamp(self):
        """Verify result includes timestamp."""
        result = CameraValidationResult(camera_id="CAM-001")
        assert result.timestamp is not None
        assert isinstance(result.timestamp, datetime)

    def test_result_has_message(self):
        """Verify result includes message field."""
        result = CameraValidationResult(camera_id="CAM-001", message="Test message")
        assert result.message == "Test message"

    def test_result_has_frame_quality(self):
        """Verify result includes frame quality score."""
        result = CameraValidationResult(camera_id="CAM-001", frame_quality=0.85)
        assert result.frame_quality == 0.85

    def test_result_default_frame_quality(self):
        """Verify default frame quality is 0.0."""
        result = CameraValidationResult(camera_id="CAM-001")
        assert result.frame_quality == 0.0

    def test_result_has_equipment_status(self):
        """Verify result includes equipment status."""
        result = CameraValidationResult(
            camera_id="CAM-001",
            equipment_visible=True,
            equipment_status="OK"
        )
        assert result.equipment_visible is True
        assert result.equipment_status == "OK"

    def test_result_default_equipment_status(self):
        """Verify default equipment status is UNKNOWN."""
        result = CameraValidationResult(camera_id="CAM-001")
        assert result.equipment_status == "UNKNOWN"


class TestValidationError:
    """Test validation error exception."""

    def test_error_created_with_message(self):
        """Verify error stores message."""
        error = ValidationError("Camera connection failed")
        assert str(error) == "Camera connection failed"

    def test_error_created_with_camera_id(self):
        """Verify error stores camera ID."""
        error = ValidationError("Camera connection failed", camera_id="CAM-001")
        assert error.camera_id == "CAM-001"

    def test_error_default_camera_id(self):
        """Verify default camera ID is None."""
        error = ValidationError("General error")
        assert error.camera_id is None


class TestCameraNode:
    """Test camera node configuration."""

    def test_node_created_with_id_and_url(self):
        """Verify node stores ID and URL."""
        node = CameraNode(camera_id="CAM-001", rtsp_url="rtsp://192.168.1.100/stream")
        assert node.camera_id == "CAM-001"
        assert node.rtsp_url == "rtsp://192.168.1.100/stream"

    def test_node_has_default_timeout(self):
        """Verify default timeout is 5 seconds."""
        node = CameraNode(camera_id="CAM-001", rtsp_url="rtsp://192.168.1.100/stream")
        assert node.timeout_seconds == 5

    def test_node_has_custom_timeout(self):
        """Verify custom timeout is stored."""
        node = CameraNode(
            camera_id="CAM-001",
            rtsp_url="rtsp://192.168.1.100/stream",
            timeout_seconds=10
        )
        assert node.timeout_seconds == 10

    def test_node_has_location(self):
        """Verify node stores location."""
        node = CameraNode(
            camera_id="CAM-001",
            rtsp_url="rtsp://192.168.1.100/stream",
            location="North Gate"
        )
        assert node.location == "North Gate"

    def test_node_has_equipment_zone(self):
        """Verify node stores equipment zone."""
        node = CameraNode(
            camera_id="CAM-001",
            rtsp_url="rtsp://192.168.1.100/stream",
            equipment_zone="Valve-Cluster-A"
        )
        assert node.equipment_zone == "Valve-Cluster-A"


class TestCameraValidator:
    """Test camera validator functionality."""

    def test_validator_created_with_sector_id(self):
        """Verify validator stores sector ID."""
        validator = CameraValidator(sector_id="NW-001")
        assert validator.sector_id == "NW-001"

    def test_validator_has_default_sector_id(self):
        """Verify default sector ID."""
        validator = CameraValidator()
        assert validator.sector_id == "NW-001"

    def test_validator_initializes_empty_nodes(self):
        """Verify validator starts with empty camera nodes."""
        validator = CameraValidator()
        assert validator.camera_nodes == []

    def test_add_camera_node(self):
        """Verify camera nodes can be added."""
        validator = CameraValidator()
        node = CameraNode(camera_id="CAM-001", rtsp_url="rtsp://192.168.1.100/stream")
        validator.add_camera_node(node)
        assert len(validator.camera_nodes) == 1
        assert validator.camera_nodes[0].camera_id == "CAM-001"

    def test_add_multiple_camera_nodes(self):
        """Verify multiple camera nodes can be added."""
        validator = CameraValidator()
        validator.add_camera_node(
            CameraNode(camera_id="CAM-001", rtsp_url="rtsp://cam1/stream")
        )
        validator.add_camera_node(
            CameraNode(camera_id="CAM-002", rtsp_url="rtsp://cam2/stream")
        )
        validator.add_camera_node(
            CameraNode(camera_id="CAM-003", rtsp_url="rtsp://cam3/stream")
        )
        assert len(validator.camera_nodes) == 3

    def test_validate_single_camera_success(self):
        """Verify successful camera validation."""
        validator = CameraValidator()
        node = CameraNode(camera_id="CAM-001", rtsp_url="rtsp://cam1/stream")
        validator.add_camera_node(node)

        with patch.object(validator, '_validate_camera_connection') as mock_conn:
            with patch.object(validator, '_capture_frame') as mock_frame:
                with patch.object(validator, '_check_equipment_visibility') as mock_equip:
                    mock_conn.return_value = (True, "Connection OK")
                    mock_frame.return_value = (True, 0.92, "Frame captured")
                    mock_equip.return_value = (True, "Equipment visible")

                    result = validator.validate_camera(node)

                    assert result.status == ValidationStatus.PASS
                    assert result.camera_id == "CAM-001"
                    assert result.frame_quality == 0.92
                    assert result.equipment_status == "OK"

    def test_validate_single_camera_connection_failure(self):
        """Verify failed camera connection."""
        validator = CameraValidator()
        node = CameraNode(camera_id="CAM-001", rtsp_url="rtsp://cam1/stream")
        validator.add_camera_node(node)

        with patch.object(validator, '_validate_camera_connection') as mock_conn:
            mock_conn.return_value = (False, "Connection timeout")

            result = validator.validate_camera(node)

            assert result.status == ValidationStatus.FAIL
            assert "Connection timeout" in result.message

    def test_validate_single_camera_frame_capture_failure(self):
        """Verify failed frame capture."""
        validator = CameraValidator()
        node = CameraNode(camera_id="CAM-001", rtsp_url="rtsp://cam1/stream")
        validator.add_camera_node(node)

        with patch.object(validator, '_validate_camera_connection') as mock_conn:
            with patch.object(validator, '_capture_frame') as mock_frame:
                mock_conn.return_value = (True, "Connection OK")
                mock_frame.return_value = (False, 0.0, "Frame capture failed")

                result = validator.validate_camera(node)

                assert result.status == ValidationStatus.FAIL
                assert "Frame capture failed" in result.message

    def test_validate_single_camera_equipment_not_visible(self):
        """Verify equipment visibility check failure."""
        validator = CameraValidator()
        node = CameraNode(camera_id="CAM-001", rtsp_url="rtsp://cam1/stream")
        validator.add_camera_node(node)

        with patch.object(validator, '_validate_camera_connection') as mock_conn:
            with patch.object(validator, '_capture_frame') as mock_frame:
                with patch.object(validator, '_check_equipment_visibility') as mock_equip:
                    mock_conn.return_value = (True, "Connection OK")
                    mock_frame.return_value = (True, 0.85, "Frame captured")
                    mock_equip.return_value = (False, "Equipment not visible")

                    result = validator.validate_camera(node)

                    assert result.status == ValidationStatus.FAIL
                    assert "Equipment not visible" in result.message

    def test_validate_all_cameras_empty_list(self):
        """Verify validation with no cameras returns empty results."""
        validator = CameraValidator()
        results = validator.validate_all_cameras()
        assert results == []

    def test_validate_all_cameras_multiple(self):
        """Verify validation of multiple cameras."""
        validator = CameraValidator()
        validator.add_camera_node(
            CameraNode(camera_id="CAM-001", rtsp_url="rtsp://cam1/stream")
        )
        validator.add_camera_node(
            CameraNode(camera_id="CAM-002", rtsp_url="rtsp://cam2/stream")
        )

        with patch.object(validator, 'validate_camera') as mock_validate:
            mock_validate.side_effect = [
                CameraValidationResult(camera_id="CAM-001", status=ValidationStatus.PASS),
                CameraValidationResult(camera_id="CAM-002", status=ValidationStatus.FAIL)
            ]

            results = validator.validate_all_cameras()

            assert len(results) == 2
            assert mock_validate.call_count == 2

    def test_all_cameras_pass_empty_list(self):
        """Verify all_cameras_pass with empty list returns True."""
        validator = CameraValidator()
        assert validator.all_cameras_pass([]) is True

    def test_all_cameras_pass_all_pass(self):
        """Verify all_cameras_pass when all cameras pass."""
        validator = CameraValidator()
        results = [
            CameraValidationResult(camera_id="CAM-001", status=ValidationStatus.PASS),
            CameraValidationResult(camera_id="CAM-002", status=ValidationStatus.PASS)
        ]
        assert validator.all_cameras_pass(results) is True

    def test_all_cameras_pass_one_fails(self):
        """Verify all_cameras_pass when one camera fails."""
        validator = CameraValidator()
        results = [
            CameraValidationResult(camera_id="CAM-001", status=ValidationStatus.PASS),
            CameraValidationResult(camera_id="CAM-002", status=ValidationStatus.FAIL)
        ]
        assert validator.all_cameras_pass(results) is False

    def test_all_cameras_pass_warning_treated_as_fail(self):
        """Verify all_cameras_pass treats WARNING as failure."""
        validator = CameraValidator()
        results = [
            CameraValidationResult(camera_id="CAM-001", status=ValidationStatus.PASS),
            CameraValidationResult(camera_id="CAM-002", status=ValidationStatus.WARNING)
        ]
        assert validator.all_cameras_pass(results) is False

    def test_generate_validation_report(self):
        """Verify validation report generation."""
        validator = CameraValidator(sector_id="NW-001")
        results = [
            CameraValidationResult(
                camera_id="CAM-001",
                status=ValidationStatus.PASS,
                frame_quality=0.92,
                equipment_status="OK"
            ),
            CameraValidationResult(
                camera_id="CAM-002",
                status=ValidationStatus.FAIL,
                message="Connection timeout"
            )
        ]

        report = validator.generate_validation_report(results)

        assert "NW-001" in report
        assert "CAM-001" in report
        assert "CAM-002" in report
        assert "PASS" in report
        assert "FAIL" in report

    def test_get_failed_cameras(self):
        """Verify failed cameras extraction."""
        validator = CameraValidator()
        results = [
            CameraValidationResult(camera_id="CAM-001", status=ValidationStatus.PASS),
            CameraValidationResult(camera_id="CAM-002", status=ValidationStatus.FAIL),
            CameraValidationResult(camera_id="CAM-003", status=ValidationStatus.PASS),
            CameraValidationResult(camera_id="CAM-004", status=ValidationStatus.WARNING)
        ]

        failed = validator.get_failed_cameras(results)

        assert len(failed) == 2
        assert failed[0].camera_id == "CAM-002"
        assert failed[1].camera_id == "CAM-004"


class TestCameraValidatorIntegration:
    """Integration tests for camera validator."""

    def test_validator_with_default_nw_cameras(self):
        """Verify validator with default NW sector camera configuration."""
        validator = CameraValidator.create_default_nw_config()

        assert len(validator.camera_nodes) > 0
        assert all(node.camera_id.startswith("NW-CAM-") for node in validator.camera_nodes)

    def test_validator_default_config_has_required_fields(self):
        """Verify default config cameras have required fields."""
        validator = CameraValidator.create_default_nw_config()

        for node in validator.camera_nodes:
            assert node.camera_id is not None
            assert node.rtsp_url is not None
            assert node.location is not None
            assert node.equipment_zone is not None
