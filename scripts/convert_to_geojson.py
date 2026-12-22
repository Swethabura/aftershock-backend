import json
from pathlib import Path

SOURCE_FILE = Path("data/geography/selected_wards.json")
OUTPUT_FILE = Path("data/geography/hyderabad_zones.geojson")


def calculate_signed_area(ring):
    area = 0

    for index in range(len(ring) - 1):
        x1, y1 = ring[index]
        x2, y2 = ring[index + 1]

        area += (x1 * y2) - (x2 * y1)

    return area / 2


def convert_ring(ring, is_exterior):
    area = calculate_signed_area(ring)

    # GeoJSON exterior rings should be counterclockwise.
    # Interior rings should be clockwise.
    if is_exterior and area < 0:
        return list(reversed(ring))

    if not is_exterior and area > 0:
        return list(reversed(ring))

    return ring


with SOURCE_FILE.open(encoding="utf-8") as file:
    data = json.load(file)

geojson_features = []

for feature in data["features"]:
    attributes = feature["attributes"]
    esri_rings = feature["geometry"]["rings"]

    if not esri_rings:
        raise ValueError(f"No polygon rings found for {attributes['ward']}")

    converted_rings = []

    for index, ring in enumerate(esri_rings):
        if ring[0] != ring[-1]:
            raise ValueError(f"Unclosed ring found in {attributes['ward']}")

        converted_ring = convert_ring(ring, is_exterior=(index == 0))

        converted_rings.append(converted_ring)

    geojson_feature = {
        "type": "Feature",
        "properties": {
            "ward": attributes["ward"],
            "circle": attributes["CIRCLE"],
            "zone": attributes["ZONE"],
        },
        "geometry": {
            "type": "Polygon",
            "coordinates": converted_rings,
        },
    }

    geojson_features.append(geojson_feature)

geojson_data = {"type": "FeatureCollection", "features": geojson_features}

with OUTPUT_FILE.open("w", encoding="utf-8") as file:
    json.dump(geojson_data, file, indent=2)


print("GeoJSON conversion successful!")
print("Total features:", len(geojson_features))
print("Output:", OUTPUT_FILE)
