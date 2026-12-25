from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CityZone, FloodAssessment, SimulationRun

RISK_PRIORITY = {
    "CRITICAL": 4,
    "HIGH": 3,
    "MODERATE": 2,
    "LOW": 1,
}


async def get_flood_intelligence(db: AsyncSession) -> dict | None:
    
    simulation_result = await db.execute(
        select(SimulationRun)
        .order_by(SimulationRun.started_at.desc())
        .limit(1)
    )
    
    simulation = simulation_result.scalar_one_or_none()
    
    if simulation is None:
        return None
    
    simulation_id = simulation.id
    
    latest_timestep = (
        select(func.max(FloodAssessment.timestep_index))
        .where(FloodAssessment.simulation_id == simulation_id)
        .scalar_subquery()
    )

    result = await db.execute(
        select(FloodAssessment, CityZone)
        .join(CityZone, FloodAssessment.zone_id == CityZone.id)
        .where(
            FloodAssessment.simulation_id == simulation_id,
            FloodAssessment.timestep_index == latest_timestep,
        )
    )

    rows = result.all()

    if not rows:
        return None

    risk_summary = {
        "LOW": 0,
        "MODERATE": 0,
        "HIGH": 0,
        "CRITICAL": 0,
    }

    ranked_zones = []

    for assessment, zone in rows:
        risk_level = assessment.risk_level

        risk_summary[risk_level] += 1

        ranked_zones.append(
            {
                "zone_id": zone.id,
                "zone_name": zone.name,
                "zone_code": zone.code,
                "flood_depth_mm": assessment.flood_depth_mm,
                "risk_level": risk_level,
            }
        )

    ranked_zones.sort(
        key=lambda zone: (
            RISK_PRIORITY[zone["risk_level"]],
            zone["flood_depth_mm"],
        ),
        reverse=True,
    )

    affected_zones = [zone for zone in ranked_zones if zone["risk_level"] != "LOW"]

    return {
        "simulation_id": simulation_id,
        "total_zones": len(ranked_zones),
        "risk_summary": risk_summary,
        "highest_risk_zone": (ranked_zones[0] if ranked_zones else None),
        "affected_zones": affected_zones,
        "ranked_zones": ranked_zones,
    }
