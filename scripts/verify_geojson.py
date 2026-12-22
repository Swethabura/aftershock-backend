import json
from pathlib import Path

file_path = Path("data/geography/hyderabad_zones.geojson")

with file_path.open(encoding="utf-8") as file:
    data = json.load(file)


assert data["type"] == "FeatureCollection"
assert len(data["features"]) == 8

for feature in data["features"]:
    assert feature["type"] == "Feature"
    assert feature["geometry"]["type"] == "Polygon"

    properties = feature["properties"]
    rings = feature["geometry"]["coordinates"]

    print(f"{properties['ward']} | Rings: {len(rings)}")

print("\nGeoJSON validation passed!")
