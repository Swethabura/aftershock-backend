import asyncio
import json
from pathlib import Path

from geoalchemy2.shape import from_shape
from shapely.geometry import LineString, shape
from sqlalchemy import select

from app.database.session import AsyncSessionLocal, engine
from app.models import CityZone, Road

SOURCE_FILE = Path("data/geography/hyderabad_zones.geojson")

ROADS = [
    ("Gachibowli - Madhapur", "HYD-RD-001", "HYD-WARD-105", "HYD-WARD-107"),
    ("Madhapur - Kukatpally", "HYD-RD-002", "HYD-WARD-107", "HYD-WARD-121"),
    ("Madhapur - Begumpet", "HYD-RD-003", "HYD-WARD-107", "HYD-WARD-149"),
    ("Begumpet - Banjara Hills", "HYD-RD-004", "HYD-WARD-149", "HYD-WARD-93"),
    ("Banjara Hills - Pather Gatti", "HYD-RD-005", "HYD-WARD-93", "HYD-WARD-32"),
    ("Pather Gatti - Uppal", "HYD-RD-006", "HYD-WARD-32", "HYD-WARD-10"),
    ("Uppal - Vanasthalipuram", "HYD-RD-007", "HYD-WARD-10", "HYD-WARD-15"),
    ("Kukatpally - Begumpet", "HYD-RD-008", "HYD-WARD-121", "HYD-WARD-149"),
]


def load_ward_points():
    with SOURCE_FILE.open(encoding="utf-8") as file:
        data = json.load(file)
        
    points = {}
    
    for feature in data["features"]:
        properties = feature["properties"]
        ward_name = properties["ward"]
        geometry = shape(feature["geometry"])

        if geometry.is_empty or not geometry.is_valid:
            raise ValueError(f"Invalid geometry: {ward_name}")

        points[ward_name] = geometry.representative_point()

    return points

async def seed_roads():
    ward_points = load_ward_points()
    
    inserted_count = 0
    skipped_count = 0
    
    async with AsyncSessionLocal() as session:
        async with session.begin():
            for name, code, start_code, end_code, in ROADS:
                existing_result = await session.execute(
                    select(Road).where(
                        Road.code == code
                    )
                )
                
                if existing_result.scalar_one_or_none():
                    skipped_count += 1
                    print(f"Already exists: {name}")
                    continue
                
                start_result = await session.execute(
                    select(CityZone).where(CityZone.code == start_code)
                )
                end_result = await session.execute(
                    select(CityZone).where(CityZone.code == end_code)
                )
                
                start_zone = start_result.scalar_one_or_none()
                end_zone = end_result.scalar_one_or_none()
                
                if start_zone is None or end_zone is None:
                    raise ValueError(
                        f"Could not find both zones for road: {name}"
                    )
                
                start_point = ward_points[start_zone.name]
                end_point = ward_points[end_zone.name]
                
                road_geometry = LineString([
                    (start_point.x, start_point.y),
                    (end_point.x, end_point.y),
                ])
                
                road = Road(
                    name=name,
                    code=code,
                    start_zone_id=start_zone.id,
                    end_zone_id=end_zone.id,
                    road_type="PRIMARY",
                    is_operational=True,
                    geometry=from_shape(road_geometry, 4326)
                )
                
                session.add(road)
                inserted_count += 1
                print(f"Inserted: {name}")
    
    print("\nRoad seeding completed!")
    print("Inserted:", inserted_count)
    print("Skipped:", skipped_count)
    
async def main():
    try:
        await seed_roads()
    finally:
        await engine.dispose()
        
if __name__=="__main__":
    asyncio.run(main())