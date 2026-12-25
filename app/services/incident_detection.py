from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import FloodIncident

INCIDENT_RISK_LEVELS = {"HIGH", "CRITICAL"}


async def update_flood_incidents(
    db: AsyncSession,
    simulation_id,
    assessments: list[dict],
    zone_id_by_code: dict[str, int],
) -> None:

    for assessment in assessments:
        zone_id = zone_id_by_code[assessment["zone_code"]]
        risk_level = assessment["risk_level"]
        flood_depth = assessment["flood_depth_mm"]

        existing_result = await db.execute(
            select(FloodIncident).where(
                FloodIncident.simulation_id == simulation_id,
                FloodIncident.zone_id == zone_id,
            )
        )

        incident = existing_result.scalar_one_or_none()

        if risk_level in INCIDENT_RISK_LEVELS:
            if incident is None:
                db.add(
                    FloodIncident(
                        simulation_id=simulation_id,
                        zone_id=zone_id,
                        severity=risk_level,
                        status="ACTIVE",
                        current_flood_depth_mm=flood_depth,
                        peak_flood_depth_mm=flood_depth,
                    )
                )
            else:
                incident.severity = risk_level
                incident.status = "ACTIVE"
                incident.current_flood_depth_mm = flood_depth
                incident.peak_flood_depth_mm = max(
                    incident.peak_flood_depth_mm,
                    flood_depth,
                )
                incident.resolved_at = None

        elif incident is not None and incident.status == "ACTIVE":
            incident.status = "RESOLVED"
            incident.resolved_at = func.now()
            incident.current_flood_depth_mm = flood_depth