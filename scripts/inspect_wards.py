import json
from pathlib import Path

file_path = Path("data/geography/hyderabad_wards.json")

with file_path.open(encoding="utf-8") as file:
    data = json.load(file)

print("Total wards:", len(data["features"]))
print("\nnAvailable wards:\n")

for feature in data["features"]:
    attributes = feature["attributes"]

    zone = attributes["ZONE"]
    circle = attributes["CIRCLE"]
    ward = attributes["ward"]

    print(f"{zone} | {circle} | {ward}")
