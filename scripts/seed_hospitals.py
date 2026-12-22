import asyncio

from shapely.geometry import Point
from geoalchemy2.shape import from_shape
from sqlalchemy import select

from app.database.session import AsyncSessionLocal, engine
from app.models import CityZone, Hospital


HOSPITALS = [
    {
        "name": "AIG Hospitals",
        "code": "HOSP-AIG-GACHIBOWLI",
        "address": "Mindspace Road, Gachibowli, Hyderabad",
        "total_beds": 800,
        "available_beds": 240,
        "latitude": 17.4432083,
        "longitude": 78.3661953,
        "zone_code": "HYD-WARD-105",
    },
    {
        "name": "Gandhi Hospital",
        "code": "HOSP-GANDHI-SECUNDERABAD",
        "address": "Musheerabad, Secunderabad, Hyderabad",
        "total_beds": 1200,
        "available_beds": 360,
        "latitude": 17.4231010,
        "longitude": 78.5036034,
        "zone_code": "HYD-WARD-149",
    },
    {
        "name": "Osmania General Hospital",
        "code": "HOSP-OSMANIA-AFZALGUNJ",
        "address": "Afzalgunj, Hyderabad",
        "total_beds": 1000,
        "available_beds": 300,
        "latitude": 17.3728870,
        "longitude": 78.4735108,
        "zone_code": "HYD-WARD-32",
    },
]


async def seed_hospital():
    inserted_count = 0
    skipped_count = 0

    async with AsyncSessionLocal() as session:
        async with session.begin():
            for hospital_data in HOSPITALS:
                result = await session.execute(
                    select(Hospital).where(Hospital.code == hospital_data["code"])
                )

                existing_hospital = result.scalar_one_or_none()

                if existing_hospital:
                    skipped_count += 1
                    print(f"Already exists: {hospital_data['name']}")
                    continue

                zone_result = await session.execute(
                    select(CityZone).where(CityZone.code == hospital_data["zone_code"])
                )

                zone = zone_result.scalar_one_or_none()

                if zone is None:
                    raise ValueError(f"Zone not found: {hospital_data['zone_code']}")

                location = Point(
                    hospital_data["longitude"],
                    hospital_data["latitude"],
                )

                hospital = Hospital(
                    name=hospital_data["name"],
                    code=hospital_data["code"],
                    address=hospital_data["address"],
                    total_beds=hospital_data["total_beds"],
                    available_beds=hospital_data["available_beds"],
                    location=from_shape(location, srid=4326),
                    zone_id=zone.id
                )

                session.add(hospital)
                inserted_count += 1

                print(f"Added: {hospital_data['name']}")

    print("\nHospital seeding completed!")
    print("Inserted:", inserted_count)
    print("Skipped:", skipped_count)


async def main():
    try:
        await seed_hospital()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
