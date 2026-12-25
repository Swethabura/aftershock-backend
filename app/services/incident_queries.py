from sqlalchemy import case, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CityZone, FloodIncident, SimulationRun


async def get_latest_simulation_incidents(db: AsyncSession) -> dict | None:
    simulation_result = await db.execute(
        select(SimulationRun.id)
        .order_by(SimulationRun.started_at.desc())
        .limit(1)
    )
    simulation_id = simulation_result.scalar_one_or_none()

    if simulation_id is None:
        return None

    result = await db.execute(
        select(FloodIncident, CityZone.name, CityZone.code)
        .join(CityZone, FloodIncident.zone_id == CityZone.id)
        .where(FloodIncident.simulation_id == simulation_id)
        .order_by(
            case(
                (FloodIncident.severity == "CRITICAL", 1),
                (FloodIncident.severity == "HIGH", 2),
                else_=3,
            ),
            FloodIncident.current_flood_depth_mm.desc(),
        )
    )

    rows = result.all()

    return {
        "simulation_id": simulation_id,
        "total_incidents": len(rows),
        "incidents": [
            {
                "id": incident.id,
                "zone_id": incident.zone_id,
                "zone_name": zone_name,
                "zone_code": zone_code,
                "severity": incident.severity,
                "status": incident.status,
                "current_flood_depth_mm": incident.current_flood_depth_mm,
                "peak_flood_depth_mm": incident.peak_flood_depth_mm,
                "detected_at": incident.detected_at,
                "last_detected_at": incident.last_detected_at,
                "resolved_at": incident.resolved_at,
            }
            for incident, zone_name, zone_code in rows
        ],
    }