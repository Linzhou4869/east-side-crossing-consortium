"""
North-West Sector Irrigation Management System
Camera Validation Module

Provides real-time camera validation for equipment integrity verification
before irrigation workflow execution.
"""

from enum import Enum
from datetime import datetime
from typing import List, Tuple, Optional
from dataclasses import dataclass, field


class ValidationStatus(Enum):
    """Camera validation status levels."""
    PASS = 0
    WARNING = 1
    FAIL = 2


@dataclass
class CameraValidationResult:
    """Result of a single camera validation."""
    camera_id: str
    status: ValidationStatus = ValidationStatus.FAIL
    timestamp: datetime = field(default_factory=datetime.now)
    message: str = ""
    frame_quality: float = 0.0
    equipment_visible: bool = False
    equipment_status: str = "UNKNOWN"


class ValidationError(Exception):
    """Exception raised for camera validation errors."""

    def __init__(self, message: str, camera_id: Optional[str] = None):
        super().__init__(message)
        self.message = message
        self.camera_id = camera_id


@dataclass
class CameraNode:
    """Configuration for a single camera node."""
    camera_id: str
    rtsp_url: str
    timeout_seconds: int = 5
    location: str = ""
    equipment_zone: str = ""


class CameraValidator:
    """
    Validates camera connectivity and equipment visibility.

    Performs three-stage validation:
    1. Connection verification (RTSP stream accessible)
    2. Frame capture (valid image data)
    3. Equipment visibility (critical equipment in frame)
    """

    def __init__(self, sector_id: str = "NW-001"):
        self.sector_id = sector_id
        self.camera_nodes: List[CameraNode] = []

    def add_camera_node(self, node: CameraNode):
        """Add a camera node to the validation list."""
        self.camera_nodes.append(node)

    def validate_camera(self, node: CameraNode) -> CameraValidationResult:
        """
        Validate a single camera node.

        Args:
            node: CameraNode to validate

        Returns:
            CameraValidationResult with status and details
        """
        result = CameraValidationResult(camera_id=node.camera_id)

        # Stage 1: Connection verification
        connected, conn_message = self._validate_camera_connection(node)
        if not connected:
            result.status = ValidationStatus.FAIL
            result.message = f"Connection failed: {conn_message}"
            return result

        # Stage 2: Frame capture
        frame_ok, quality, frame_message = self._capture_frame(node)
        if not frame_ok:
            result.status = ValidationStatus.FAIL
            result.message = f"Frame capture failed: {frame_message}"
            return result

        result.frame_quality = quality

        # Stage 3: Equipment visibility
        equip_visible, equip_message = self._check_equipment_visibility(node)
        if not equip_visible:
            result.status = ValidationStatus.FAIL
            result.message = f"Equipment check failed: {equip_message}"
            result.equipment_visible = False
            return result

        # All checks passed
        result.status = ValidationStatus.PASS
        result.message = "All checks passed"
        result.equipment_visible = True
        result.equipment_status = "OK"

        return result

    def _validate_camera_connection(self, node: CameraNode) -> Tuple[bool, str]:
        """
        Verify camera connection is accessible.

        Args:
            node: CameraNode to check

        Returns:
            Tuple of (success, message)
        """
        # TODO: Implement actual RTSP connection check
        # For now, return placeholder
        return True, "Connection OK"

    def _capture_frame(self, node: CameraNode) -> Tuple[bool, float, str]:
        """
        Capture and validate a frame from the camera.

        Args:
            node: CameraNode to capture from

        Returns:
            Tuple of (success, quality_score, message)
        """
        # TODO: Implement actual frame capture using OpenCV
        # For now, return placeholder
        return True, 0.85, "Frame captured"

    def _check_equipment_visibility(
        self,
        node: CameraNode
    ) -> Tuple[bool, str]:
        """
        Check if critical equipment is visible in the camera frame.

        Args:
            node: CameraNode to check

        Returns:
            Tuple of (visible, message)
        """
        # TODO: Implement computer vision check for equipment
        # For now, return placeholder
        return True, "Equipment visible"

    def validate_all_cameras(self) -> List[CameraValidationResult]:
        """
        Validate all configured camera nodes.

        Returns:
            List of CameraValidationResult for each camera
        """
        results = []
        for node in self.camera_nodes:
            result = self.validate_camera(node)
            results.append(result)
        return results

    def all_cameras_pass(self, results: List[CameraValidationResult]) -> bool:
        """
        Check if all validation results passed.

        Args:
            results: List of validation results

        Returns:
            True if all cameras passed, False otherwise
        """
        for result in results:
            if result.status != ValidationStatus.PASS:
                return False
        return True

    def get_failed_cameras(
        self,
        results: List[CameraValidationResult]
    ) -> List[CameraValidationResult]:
        """
        Get list of failed camera results.

        Args:
            results: List of validation results

        Returns:
            List of failed validation results
        """
        return [
            r for r in results
            if r.status != ValidationStatus.PASS
        ]

    def generate_validation_report(
        self,
        results: List[CameraValidationResult]
    ) -> str:
        """
        Generate a formatted validation report.

        Args:
            results: List of validation results

        Returns:
            Formatted report string
        """
        lines = [
            "=" * 60,
            "CAMERA VALIDATION REPORT",
            "=" * 60,
            f"Sector: {self.sector_id}",
            f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Total Cameras: {len(results)}",
            "-" * 60,
        ]

        passed = sum(1 for r in results if r.status == ValidationStatus.PASS)
        failed = len(results) - passed

        lines.append(f"Passed: {passed}, Failed: {failed}")
        lines.append("-" * 60)

        for result in results:
            status_icon = "✓" if result.status == ValidationStatus.PASS else "✗"
            lines.append(
                f"[{status_icon}] {result.camera_id}: {result.status.name}"
            )
            if result.message:
                lines.append(f"    {result.message}")
            if result.frame_quality > 0:
                lines.append(f"    Frame Quality: {result.frame_quality:.2f}")
            if result.equipment_status != "UNKNOWN":
                lines.append(f"    Equipment: {result.equipment_status}")

        lines.append("=" * 60)

        return "\n".join(lines)

    @classmethod
    def create_default_nw_config(cls) -> "CameraValidator":
        """
        Create validator with default NW sector camera configuration.

        Returns:
            CameraValidator with pre-configured NW sector cameras
        """
        validator = cls(sector_id="NW-001")

        # Default NW sector camera nodes
        default_cameras = [
            CameraNode(
                camera_id="NW-CAM-001",
                rtsp_url="rtsp://192.168.1.101/stream",
                location="North Gate",
                equipment_zone="Main Valve Cluster"
            ),
            CameraNode(
                camera_id="NW-CAM-002",
                rtsp_url="rtsp://192.168.1.102/stream",
                location="Pump Station A",
                equipment_zone="Pump Array 1"
            ),
            CameraNode(
                camera_id="NW-CAM-003",
                rtsp_url="rtsp://192.168.1.103/stream",
                location="Pump Station B",
                equipment_zone="Pump Array 2"
            ),
            CameraNode(
                camera_id="NW-CAM-004",
                rtsp_url="rtsp://192.168.1.104/stream",
                location="Flow Meter Station",
                equipment_zone="Primary Flow Meters"
            ),
        ]

        for camera in default_cameras:
            validator.add_camera_node(camera)

        return validator
