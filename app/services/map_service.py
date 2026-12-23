from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from geoalchemy2.shape import to_shape
from shapely.geometry import mapping

from app.models import CityZone, Hospital, Shelter, Road


def create_feature(geometry, properties):
    return {
        "type": "Feature",
        "geometry": mapping(to_shape(geometry)),
        "properties": properties,
    }


async def get_city_map_data(db: AsyncSession):
    zones_result = await db.execute(select(CityZone).order_by(CityZone.id))

    zones = zones_result.scalars().all()

    hospitals_result = await db.execute(select(Hospital).order_by(Hospital.id))
    hospitals = hospitals_result.scalars().all()

    shelters_result = await db.execute(select(Shelter).order_by(Shelter.id))
    shelters = shelters_result.scalars().all()

    roads_result = await db.execute(select(Road).order_by(Road.id))
    roads = roads_result.scalars().all()

    features = []

    for zone in zones:
        features.append(
            create_feature(
                zone.boundary,
                {
                    "category": "zone",
                    "id": zone.id,
                    "name": zone.name,
                    "code": zone.code,
                },
            )
        )

    for hospital in hospitals:
        features.append(
            create_feature(
                hospital.location,
                {
                    "category": "hospital",
                    "id": hospital.id,
                    "name": hospital.name,
                    "code": hospital.code,
                    "zone_id": hospital.zone_id,
                    "total_beds": hospital.total_beds,
                    "available_beds": hospital.available_beds,
                },
            )
        )

        for shelter in shelters:
            features.append(
                create_feature(
                    shelter.location,
                    {
                        "category": "shelter",
                        "id": shelter.id,
                        "name": shelter.name,
                        "code": shelter.code,
                        "zone_id": shelter.zone_id,
                        "total_capacity": shelter.total_capacity,
                        "occupied_capacity": shelter.occupied_capacity,
                        "is_operational": shelter.is_operational,
                    },
                )
            )

    for road in roads:
        features.append(
            create_feature(
                road.geometry,
                {
                    "category": "road",
                    "id": road.id,
                    "name": road.name,
                    "code": road.code,
                    "start_zone_id": road.start_zone_id,
                    "end_zone_id": road.end_zone_id,
                    "road_type": road.road_type,
                    "is_operational": road.is_operational,
                },
            )
        )

    return {
        "type": "FeatureCollection",
        "features": features,
        "counts": {
            "zones": len(zones),
            "hospitals": len(hospitals),
            "shelters": len(shelters),
            "roads": len(roads),
        },
    }
