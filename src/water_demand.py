"""
North-West Sector Irrigation Management System
Water Demand Algorithm

Core water demand calculation with threshold-based alerting for:
- Soil moisture depletion (threshold: 8 mm/day)
- Ambient temperature (threshold: 39 °C)
"""

from enum import Enum
from datetime import datetime
from typing import Optional, Dict, Any


class AlertLevel(Enum):
    """Alert severity levels for irrigation system."""
    NORMAL = 0
    WARNING = 1
    CRITICAL = 2


class SoilMoistureAlert:
    """Alert for soil moisture depletion threshold."""

    def __init__(self, threshold_mm: float = 8.0):
        self.threshold_mm = threshold_mm
        self.alert_type = "SOIL_MOISTURE"


class TemperatureAlert:
    """Alert for ambient temperature threshold."""

    def __init__(self, threshold_celsius: float = 39.0):
        self.threshold_celsius = threshold_celsius
        self.alert_type = "TEMPERATURE"


class IrrigationAlert:
    """Generated alert message for irrigation system."""

    def __init__(self, alert_type: str, current_value: float, threshold: float, unit: str):
        self.alert_type = alert_type
        self.current_value = current_value
        self.threshold = threshold
        self.unit = unit
        self.timestamp = datetime.now()

    def generate_message(self) -> str:
        """Generate alert message string."""
        return (
            f"ALERT: {self.alert_type} threshold exceeded. "
            f"Current: {self.current_value} {self.unit}, "
            f"Threshold: {self.threshold} {self.unit}, "
            f"Time: {self.timestamp.isoformat()}"
        )


class WaterDemandCalculator:
    """Core water demand calculation algorithm."""

    def __init__(self, sector_id: str):
        self.sector_id = sector_id
        self.soil_moisture_threshold = 8.0
        self.temperature_threshold = 39.0

    def calculate_water_demand(
        self,
        soil_moisture_depletion: float,
        ambient_temperature: float
    ) -> Dict[str, Any]:
        """
        Calculate water demand and check for alert conditions.

        Args:
            soil_moisture_depletion: Daily soil moisture depletion in mm/day
            ambient_temperature: Current ambient temperature in °C

        Returns:
            Dictionary with water_demand, alert_triggered, alert_type, etc.
        """
        # Calculate base water demand (simple linear model)
        # Water demand increases with both depletion and temperature
        base_demand = soil_moisture_depletion * 1.0  # 1:1 ratio for depletion
        temp_factor = max(0, (ambient_temperature - 20) * 0.05)  # Increase above 20°C
        water_demand = base_demand + (base_demand * temp_factor)
        water_demand = max(0, water_demand)  # Ensure non-negative

        # Determine alert conditions
        alert_triggered = False
        alert_type = None
        alert_level = AlertLevel.NORMAL

        # Check soil moisture threshold (takes priority)
        if soil_moisture_depletion >= self.soil_moisture_threshold:
            alert_triggered = True
            alert_type = "SOIL_MOISTURE"
            if soil_moisture_depletion >= 12.0:  # Extreme threshold
                alert_level = AlertLevel.CRITICAL
            else:
                alert_level = AlertLevel.WARNING

        # Check temperature threshold (only if no soil moisture alert)
        elif ambient_temperature >= self.temperature_threshold:
            alert_triggered = True
            alert_type = "TEMPERATURE"
            if ambient_temperature >= 42.0:  # Extreme threshold
                alert_level = AlertLevel.CRITICAL
            else:
                alert_level = AlertLevel.WARNING

        return {
            'water_demand': water_demand,
            'alert_triggered': alert_triggered,
            'alert_type': alert_type,
            'alert_level': alert_level,
            'sector_id': self.sector_id,
            'timestamp': datetime.now(),
            'soil_moisture_depletion': soil_moisture_depletion,
            'ambient_temperature': ambient_temperature
        }
