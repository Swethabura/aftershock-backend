import json
from pathlib import Path

from shapely.geometry import shape
from shapely.validation import explain_validity

SOURCE_FILE = Path("data/geography/hyderabad_zones.geojson")


with SOURCE_FILE.open(encoding="utf-8") as file:
    data = json.load(file)
    
    
all_valid = True

for feature in data["features"]:
    ward = feature["properties"]["ward"]
    
    geometry = shape(feature["geometry"])
    
    is_valid = geometry.is_valid
    validity_reason = explain_validity(geometry)
    
    print(f"\nWard: {ward}")
    print(f"Geometry type: {geometry.geom_type}")
    print(f"Valid: {is_valid}")
    print(f"Reason: {validity_reason}")
    
    if geometry.is_empty:
        print("ERROR: Empty geometry")
        all_valid = False
    
    if not is_valid:
        all_valid = False
        
print("\n--------------------------")

if all_valid:
    print("All geometries are valid!")
else:
    print("Some geometries need attention.")
    raise ValueError("Invalid polygon geometry detected.")