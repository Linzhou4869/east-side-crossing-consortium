"""
Unit tests for North-West Sector Irrigation Management System
Water Demand Algorithm

Tests verify soil moisture depletion and temperature threshold alerts.
"""

import pytest
from datetime import datetime, timedelta
from src.water_demand import (
    WaterDemandCalculator,
    SoilMoistureAlert,
    TemperatureAlert,
    IrrigationAlert,
    AlertLevel
)


class TestAlertLevel:
    """Test alert level enumeration."""

    def test_alert_levels_exist(self):
        """Verify alert levels are defined."""
        assert hasattr(AlertLevel, 'NORMAL')
        assert hasattr(AlertLevel, 'WARNING')
        assert hasattr(AlertLevel, 'CRITICAL')

    def test_alert_level_ordering(self):
        """Verify alert levels have proper severity ordering."""
        assert AlertLevel.NORMAL.value < AlertLevel.WARNING.value
        assert AlertLevel.WARNING.value < AlertLevel.CRITICAL.value


class TestSoilMoistureAlert:
    """Test soil moisture depletion alert functionality."""

    def test_alert_created_with_threshold(self):
        """Verify soil moisture alert stores threshold correctly."""
        alert = SoilMoistureAlert(threshold_mm=8.0)
        assert alert.threshold_mm == 8.0

    def test_alert_has_default_threshold(self):
        """Verify default threshold is 8mm per day."""
        alert = SoilMoistureAlert()
        assert alert.threshold_mm == 8.0

    def test_alert_type_is_soil_moisture(self):
        """Verify alert identifies itself as soil moisture type."""
        alert = SoilMoistureAlert()
        assert alert.alert_type == "SOIL_MOISTURE"


class TestTemperatureAlert:
    """Test ambient temperature alert functionality."""

    def test_alert_created_with_threshold(self):
        """Verify temperature alert stores threshold correctly."""
        alert = TemperatureAlert(threshold_celsius=39.0)
        assert alert.threshold_celsius == 39.0

    def test_alert_has_default_threshold(self):
        """Verify default threshold is 39 degrees Celsius."""
        alert = TemperatureAlert()
        assert alert.threshold_celsius == 39.0

    def test_alert_type_is_temperature(self):
        """Verify alert identifies itself as temperature type."""
        alert = TemperatureAlert()
        assert alert.alert_type == "TEMPERATURE"


class TestIrrigationAlert:
    """Test irrigation alert message generation."""

    def test_soil_moisture_alert_message(self):
        """Verify soil moisture alert generates correct message."""
        alert = IrrigationAlert(
            alert_type="SOIL_MOISTURE",
            current_value=10.5,
            threshold=8.0,
            unit="mm/day"
        )
        message = alert.generate_message()
        assert "SOIL_MOISTURE" in message
        assert "10.5" in message
        assert "8.0" in message
        assert "mm/day" in message

    def test_temperature_alert_message(self):
        """Verify temperature alert generates correct message."""
        alert = IrrigationAlert(
            alert_type="TEMPERATURE",
            current_value=41.2,
            threshold=39.0,
            unit="°C"
        )
        message = alert.generate_message()
        assert "TEMPERATURE" in message
        assert "41.2" in message
        assert "39.0" in message
        assert "°C" in message

    def test_alert_has_timestamp(self):
        """Verify alert includes timestamp."""
        alert = IrrigationAlert(
            alert_type="SOIL_MOISTURE",
            current_value=9.0,
            threshold=8.0,
            unit="mm/day"
        )
        assert alert.timestamp is not None
        assert isinstance(alert.timestamp, datetime)


class TestWaterDemandCalculator:
    """Test core water demand calculation algorithm."""

    def test_calculator_initialized_with_sector_id(self):
        """Verify calculator stores sector identification."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        assert calculator.sector_id == "NW-001"

    def test_calculator_has_default_alerts(self):
        """Verify calculator initializes with default alert thresholds."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        assert calculator.soil_moisture_threshold == 8.0
        assert calculator.temperature_threshold == 39.0

    def test_calculate_water_demand_basic(self):
        """Verify basic water demand calculation returns value."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=5.0,
            ambient_temperature=25.0
        )
        assert result is not None
        assert 'water_demand' in result

    def test_no_alert_below_soil_moisture_threshold(self):
        """Verify no alert when soil moisture depletion is below 8mm/day."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=7.9,
            ambient_temperature=25.0
        )
        assert result['alert_triggered'] is False
        assert result['alert_type'] is None

    def test_alert_at_soil_moisture_threshold(self):
        """Verify alert triggers exactly at 8mm/day soil moisture depletion."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=8.0,
            ambient_temperature=25.0
        )
        assert result['alert_triggered'] is True
        assert result['alert_type'] == "SOIL_MOISTURE"

    def test_alert_above_soil_moisture_threshold(self):
        """Verify alert triggers when soil moisture depletion exceeds 8mm/day."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=10.5,
            ambient_temperature=25.0
        )
        assert result['alert_triggered'] is True
        assert result['alert_type'] == "SOIL_MOISTURE"

    def test_no_alert_below_temperature_threshold(self):
        """Verify no alert when temperature is below 39°C."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=5.0,
            ambient_temperature=38.9
        )
        assert result['alert_triggered'] is False
        assert result['alert_type'] is None

    def test_alert_at_temperature_threshold(self):
        """Verify alert triggers exactly at 39°C."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=5.0,
            ambient_temperature=39.0
        )
        assert result['alert_triggered'] is True
        assert result['alert_type'] == "TEMPERATURE"

    def test_alert_above_temperature_threshold(self):
        """Verify alert triggers when temperature exceeds 39°C."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=5.0,
            ambient_temperature=42.0
        )
        assert result['alert_triggered'] is True
        assert result['alert_type'] == "TEMPERATURE"

    def test_soil_moisture_takes_priority_over_temperature(self):
        """Verify soil moisture alert takes priority when both thresholds exceeded."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=9.0,
            ambient_temperature=40.0
        )
        assert result['alert_triggered'] is True
        assert result['alert_type'] == "SOIL_MOISTURE"

    def test_alert_includes_sector_id(self):
        """Verify alert result includes sector identification."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=10.0,
            ambient_temperature=25.0
        )
        assert result['sector_id'] == "NW-001"

    def test_alert_includes_timestamp(self):
        """Verify alert result includes timestamp."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=10.0,
            ambient_temperature=25.0
        )
        assert 'timestamp' in result
        assert result['timestamp'] is not None

    def test_water_demand_increases_with_depletion(self):
        """Verify water demand increases as soil moisture depletion increases."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result_low = calculator.calculate_water_demand(
            soil_moisture_depletion=3.0,
            ambient_temperature=25.0
        )
        result_high = calculator.calculate_water_demand(
            soil_moisture_depletion=7.0,
            ambient_temperature=25.0
        )
        assert result_high['water_demand'] > result_low['water_demand']

    def test_water_demand_increases_with_temperature(self):
        """Verify water demand increases as temperature increases."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result_low = calculator.calculate_water_demand(
            soil_moisture_depletion=5.0,
            ambient_temperature=20.0
        )
        result_high = calculator.calculate_water_demand(
            soil_moisture_depletion=5.0,
            ambient_temperature=35.0
        )
        assert result_high['water_demand'] > result_low['water_demand']

    def test_result_has_alert_level(self):
        """Verify result includes alert level classification."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result_normal = calculator.calculate_water_demand(
            soil_moisture_depletion=5.0,
            ambient_temperature=25.0
        )
        result_critical = calculator.calculate_water_demand(
            soil_moisture_depletion=12.0,
            ambient_temperature=25.0
        )
        assert result_normal['alert_level'] == AlertLevel.NORMAL
        assert result_critical['alert_level'] in [AlertLevel.WARNING, AlertLevel.CRITICAL]

    def test_extreme_soil_moisture_triggers_critical(self):
        """Verify extreme soil moisture depletion triggers critical alert."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=15.0,
            ambient_temperature=25.0
        )
        assert result['alert_level'] == AlertLevel.CRITICAL

    def test_extreme_temperature_triggers_critical(self):
        """Verify extreme temperature triggers critical alert."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=5.0,
            ambient_temperature=45.0
        )
        assert result['alert_level'] == AlertLevel.CRITICAL


class TestWaterDemandCalculatorEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_zero_soil_moisture_depletion(self):
        """Verify calculation handles zero soil moisture depletion."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=0.0,
            ambient_temperature=25.0
        )
        assert result['alert_triggered'] is False
        assert result['water_demand'] >= 0

    def test_negative_values_handled(self):
        """Verify calculation handles negative input values gracefully."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=-1.0,
            ambient_temperature=-5.0
        )
        assert result is not None

    def test_very_high_values(self):
        """Verify calculation handles very high input values."""
        calculator = WaterDemandCalculator(sector_id="NW-001")
        result = calculator.calculate_water_demand(
            soil_moisture_depletion=100.0,
            ambient_temperature=60.0
        )
        assert result['alert_triggered'] is True
        assert result['alert_level'] == AlertLevel.CRITICAL
