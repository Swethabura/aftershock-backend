from app.simulation.flood import simulate_zone_flood
from app.simulation.zone_parameters import ZONE_PARAMETERS

rainfall_mm = 200
duration_hours = 4

for zone_code in ZONE_PARAMETERS:
    result = simulate_zone_flood(
        zone_code=zone_code,
        rainfall_mm=rainfall_mm,
        duration_hours=duration_hours
    )
    
    print(
        f"{result['zone_code']} | "
        f"Depth: {result['flood_depth_mm']} mm | "
        f"Risk: {result['risk_level']}"
    )