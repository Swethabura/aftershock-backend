import json
from pathlib import Path

file_path = Path("data/geography/selected_wards.json")

with file_path.open(encoding="utf-8") as file:
    data = json.load(file)

for feature in data["features"]:
    attributes = feature["attributes"]
    rings = feature["geometry"]["rings"]

    print(f"\nWard: {attributes['ward']}")
    print(f"Zone: {attributes['ZONE']}")
    print(f"Number of rings: {len(rings)}")

    for index, ring in enumerate(rings):
        print(f"Ring {index + 1}: {len(ring)} coordinates")
