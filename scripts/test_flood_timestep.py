from app.simulation.flood import simulate_flood_timestep
from app.simulation.zone_parameters import ZONE_PARAMETERS

rainfall = {}

for zone_code in ZONE_PARAMETERS:
    rainfall[zone_code] = 10.0

previous_depths = {}

result = simulate_flood_timestep(
    rainfall_by_zone=rainfall,
    previous_water_depths=previous_depths,
    duration_hours=0.25,
)

for assessment in result["assessments"]:
    print(assessment)

print("\nUpdated water levels:")
print(result["water_depths"])
