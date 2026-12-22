import json

from pathlib import Path


SOURCE_FILE = Path("data/geography/hyderabad_wards.json")
OUTPUT_FILE = Path("data/geography/selected_wards.json")

selected_wards = {
    "105-GACHIBOWLI",
    "107-MADHAPUR",
    "121-KUKATPALLY",
    "149-BEGUMPET",
    "93-BANJARA HILLS",
    "32-PATHER GATTI",
    "10-UPPAL",
    "15-VANASTHALIPURAM",
}

with SOURCE_FILE.open(encoding="utf-8") as file:
    data = json.load(file)

selected_features = []

for feature in data["features"]:
    ward_name = feature["attributes"]["ward"]

    if ward_name in selected_wards:
        selected_features.append(feature)

if len(selected_features) != len(selected_wards):
    raise ValueError(
        f"Expected {len(selected_wards)} wards, but found {len(selected_features)}. "
    )

selected_data = {
    "geometryType": data["geometryType"],
    "spatialReference": data["spatialReference"],
    "features": selected_features,
}

with OUTPUT_FILE.open("w", encoding="utf-8") as file:
    json.dump(selected_data, file, indent=2)

print(f"Selected {len(selected_features)} wards successfully.")

for feature in selected_features:
    print(feature["attributes"]["ward"])
