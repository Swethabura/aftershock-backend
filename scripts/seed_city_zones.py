import asyncio
import json
from pathlib import Path

from geoalchemy2.shape import from_shape
from shapely.geometry import shape

from sqlalchemy import select

from app.database.session import AsyncSessionLocal, engine
from app.models import CityZone


SOURCE_FILE = Path("data/geography/hyderabad_zones.geojson")


def load_zones():
    with SOURCE_FILE.open(encoding="utf-8") as file:
        data = json.load(file)

    zones = []

    for feature in data["features"]:
        attributes = feature["properties"]

        geometry = shape(feature["geometry"])

        if geometry.is_empty or not geometry.is_valid:
            raise ValueError(f"Invalid geometry: {attributes['ward']}")

        if geometry.geom_type != "Polygon":
            raise ValueError(f"Unexpected geometry type: {geometry.geom_type}")

        ward_name = attributes["ward"]
        ward_number = ward_name.split("-", 1)[0]

        zones.append(
            {
                "name": ward_name,
                "code": f"HYD-WARD-{ward_number}",
                "description": (
                    f"Circle: {attributes['circle']}; "
                    f"Administrative zone: {attributes['zone']}"
                ),
                "boundary": from_shape(geometry, srid=4326),
            }
        )

    return zones


async def seed_city_zones():
    zones = load_zones()

    inserted_count = 0
    skipped_count = 0

    async with AsyncSessionLocal() as session:
        async with session.begin():
            for zone_data in zones:
                result = await session.execute(
                    select(CityZone).where(CityZone.code == zone_data["code"])
                )

                existing_zone = result.scalar_one_or_none()

                if existing_zone:
                    skipped_count += 1
                    print(f"Already exists: {zone_data['name']}")
                    continue

                city_zone = CityZone(**zone_data)

                session.add(city_zone)

                inserted_count += 1

                print(f"Inserted: {zone_data['name']}")

    print("\nSeeding completed!")
    print("Inserted:", inserted_count)
    print("Skipped:", skipped_count)


async def main():
    try:
        await seed_city_zones()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
