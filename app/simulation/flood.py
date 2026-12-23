from enum import Enum

from app.simulation.zone_parameters import ZONE_PARAMETERS


class FloodRisk(str, Enum):
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


def calculate_flood_depth(
    rainfall_mm: float,
    duration_hours: float,
    runoff_coefficient: float,
    drainage_capacity_mm_per_hour: float,
) -> float:

    if rainfall_mm < 0:
        raise ValueError("Rainfall cannot be negative")
    if duration_hours <= 0:
        raise ValueError("Duration must be greater than zero")
    if not 0 <= runoff_coefficient <= 1:
        raise ValueError("Runoff coefficient must be between 0 and 1")
    if drainage_capacity_mm_per_hour < 0:
        raise ValueError("Drainage capacity cannot be negative")

    runoff = rainfall_mm * runoff_coefficient

    drainage = drainage_capacity_mm_per_hour * duration_hours

    flood_depth = max(0, runoff - drainage)

    return round(flood_depth, 2)


def classify_flood_risk(flood_depth_mm: float) -> FloodRisk:
    if flood_depth_mm < 50:
        return FloodRisk.LOW
    if flood_depth_mm < 150:
        return FloodRisk.MODERATE
    if flood_depth_mm < 300:
        return FloodRisk.HIGH
    return FloodRisk.CRITICAL


def simulate_zone_flood(
    zone_code: str, rainfall_mm: float, duration_hours: float
) -> dict:
    parameters = ZONE_PARAMETERS.get(zone_code)

    if parameters is None:
        raise ValueError(f"Unknown zone: {zone_code}")

    flood_depth = calculate_flood_depth(
        rainfall_mm=rainfall_mm,
        runoff_coefficient=parameters["runoff_coefficient"],
        duration_hours=duration_hours,
        drainage_capacity_mm_per_hour=parameters["drainage_capacity"],
    )

    risk = classify_flood_risk(flood_depth)

    return {
        "zone_code": zone_code,
        "rainfall_mm": rainfall_mm,
        "flood_depth_mm": flood_depth,
        "risk_level": risk.value,
    }


def calculate_next_water_depth(
    previous_water_depth_mm: float,
    rainfall_mm: float,
    duration_hours: float,
    runoff_coefficient: float,
    drainage_capacity_mm_per_hour: float,
) -> float:
    if previous_water_depth_mm < 0:
        raise ValueError("Previous water depth cannot be negative")

    if rainfall_mm < 0:
        raise ValueError("Rainfall cannot be negative")

    if duration_hours <= 0:
        raise ValueError("Duration must be greater than zero")

    if not 0 <= runoff_coefficient <= 1:
        raise ValueError("Runoff coefficient must be between 0 and 1")

    if drainage_capacity_mm_per_hour < 0:
        raise ValueError("Drainage capacity cannot be negative")

    runoff = rainfall_mm * runoff_coefficient
    drainage = drainage_capacity_mm_per_hour * duration_hours

    water_depth = max(0, previous_water_depth_mm + runoff - drainage)

    return round(water_depth, 2)


def simulate_flood_timestep(
    rainfall_by_zone: dict[str, float],
    previous_water_depths: dict[str, float],
    duration_hours: float,
) -> dict:

    assessments = []
    next_water_depths = {}

    for zone_code, parameters in ZONE_PARAMETERS.items():
        if zone_code not in rainfall_by_zone:
            raise ValueError(f"Missing rainfall data for {zone_code}")

        previous_depth = previous_water_depths.get(zone_code, 0.0)

        rainfall = rainfall_by_zone[zone_code]

        water_depth = calculate_next_water_depth(
            rainfall_mm=rainfall,
            previous_water_depth_mm=previous_depth,
            duration_hours=duration_hours,
            runoff_coefficient=parameters["runoff_coefficient"],
            drainage_capacity_mm_per_hour=parameters["drainage_capacity"],
        )

        risk = classify_flood_risk(water_depth)

        assessments.append(
            {
                "zone_code": zone_code,
                "rainfall_mm": rainfall,
                "flood_depth_mm": water_depth,
                "risk_level": risk.value,
            }
        )

        next_water_depths[zone_code] = water_depth

    return {"assessments": assessments, "water_depths": next_water_depths}
