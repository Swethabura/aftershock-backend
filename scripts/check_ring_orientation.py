import json
from pathlib import Path

file_path = Path("data/geography/selected_wards.json")

with file_path.open(encoding="utf-8") as file:
    data = json.load(file)


def calculate_signed_area(ring):
    area = 0

    for index in range(len(ring) - 1):
        x1, y1 = ring[index]
        x2, y2 = ring[index + 1]

        area += (x1 * y2) - (x2 * y1)

    return area / 2


for feature in data["features"]:
    ward = feature["attributes"]["ward"]
    rings = feature["geometry"]["rings"]

    print(f"\nWard: {ward}")

    for index, ring in enumerate(rings):
        area = calculate_signed_area(ring)

        orientation = "Counterclockwise" if area > 0 else "Clockwise"

        print(f"Ring {index + 1}: {orientation} | Signed area: {area}")
