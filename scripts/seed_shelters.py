import asyncio
import json
from pathlib import Path

from geoalchemy2.shape import from_shape
from shapely.geometry import shape
from sqlalchemy import select

from app.database.session import AsyncSessionLocal, engine
from app.models import CityZone, Shelter

SOURCE_FILE = Path("data/geography/hyderabad_zones.geojson")

SHELTERS = [
    {
        "name": "Gachibowli Emergency Shelter",
        "code": "HYD-SHL-001",
        "zone_code": "HYD-WARD-105",
        "address": "Gachibowli, Hyderabad",
        "total_capacity": 500,
        "occupied_capacity": 120,
    },
    {
        "name": "Kukatpally Emergency Shelter",
        "code": "HYD-SHL-002",
        "zone_code": "HYD-WARD-121",
        "address": "Kukatpally, Hyderabad",
        "total_capacity": 400,
        "occupied_capacity": 80,
    },
    {
        "name": "Begumpet Emergency Shelter",
        "code": "HYD-SHL-003",
        "zone_code": "HYD-WARD-149",
        "address": "Begumpet, Hyderabad",
        "total_capacity": 350,
        "occupied_capacity": 60,
    },
    {
        "name": "Vanasthalipuram Emergency Shelter",
        "code": "HYD-SHL-004",
        "zone_code": "HYD-WARD-15",
        "address": "Vanasthalipuram, Hyderabad",
        "total_capacity": 450,
        "occupied_capacity": 100,
    },
]


def load_ward_points():
    with SOURCE_FILE.open(encoding="utf-8") as file:
        data = json.load(file)

    ward_points = {}

    for feature in data["features"]:
        properties = feature["properties"]
        ward_name = properties["ward"]
        geometry = shape(feature["geometry"])

        if geometry.is_empty or not geometry.is_valid:
            raise ValueError(f"Invalid ward geometry: {ward_name}")

        # A representative point is guaranteed to lie inside the polygon.
        ward_points[ward_name] = geometry.representative_point()

    return ward_points


async def seed_shelters():
    ward_points = load_ward_points()

    inserted_count = 0
    skipped_count = 0

    async with AsyncSessionLocal() as session:
        async with session.begin():
            for shelter_data in SHELTERS:
                existing_result = await session.execute(
                    select(Shelter).where(Shelter.code == shelter_data["code"])
                )

                if existing_result.scalar_one_or_none():
                    skipped_count += 1
                    print(f"Already exists: {shelter_data['name']}")
                    continue

                zone_result = await session.execute(
                    select(CityZone).where(CityZone.code == shelter_data["zone_code"])
                )

                zone = zone_result.scalar_one_or_none()

                if zone is None:
                    raise ValueError(f"Zone not found: {shelter_data['zone_code']}")

                ward_name = zone.name
                point = ward_points.get(ward_name)

                if point is None:
                    raise ValueError(f"Geometry not found for ward: {ward_name}")

                shelter = Shelter(
                    name=shelter_data["name"],
                    code=shelter_data["code"],
                    zone_id=zone.id,
                    address=shelter_data["address"],
                    total_capacity=shelter_data["total_capacity"],
                    occupied_capacity=shelter_data["occupied_capacity"],
                    is_operational=True,
                    location=from_shape(point, srid=4326),
                )

                session.add(shelter)
                inserted_count += 1

                print(f"Inserted: {shelter_data['name']}")

    print("\nShelter seeding completed!")
    print("Inserted:", inserted_count)
    print("Skipped:", skipped_count)


async def main():
    try:
        await seed_shelters()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
