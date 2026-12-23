from app.simulation.flood import calculate_flood_depth, classify_flood_risk, calculate_next_water_depth

depth = calculate_flood_depth(
    rainfall_mm=200,
    duration_hours=0.25,
    runoff_coefficient=0.8,
    drainage_capacity_mm_per_hour=10
)

risk = classify_flood_risk(depth)

print("Estimated flood depth:", depth, "mm")
print("Flood risk:", risk.value)

next_depth = calculate_next_water_depth(
    previous_water_depth_mm=depth,
    rainfall_mm=10,
    duration_hours=0.25,
    runoff_coefficient=0.8,
    drainage_capacity_mm_per_hour=10,
)

print("Next: ", next_depth)

next_depth = calculate_next_water_depth(
    previous_water_depth_mm=next_depth,
    rainfall_mm=10,
    duration_hours=0.25,
    runoff_coefficient=0.8,
    drainage_capacity_mm_per_hour=10,
)

print("Later: ", next_depth)