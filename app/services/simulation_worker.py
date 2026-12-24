from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import FloodAssessment, SimulationRun
from app.services.flood_simulation import persist_flood_timestep
from app.services.rainfall_provider import get_rainfall_by_zone


async def process_next_timestep(
    db: AsyncSession,
    simulation_id: UUID,
) -> bool:
    run_result = await db.execute(
        select(SimulationRun).where(
            SimulationRun.id == simulation_id
        )
    )
    simulation = run_result.scalar_one_or_none()

    if simulation is None or simulation.status != "RUNNING":
        return False

    last_timestep_result = await db.execute(
        select(func.max(FloodAssessment.timestep_index)).where(
            FloodAssessment.simulation_id == simulation_id
        )
    )

    last_timestep_index = last_timestep_result.scalar_one()

    next_timestep_index = (
        0 if last_timestep_index is None else last_timestep_index + 1
    )

    rainfall_by_zone = await get_rainfall_by_zone(
        db,
        next_timestep_index,
    )

    await persist_flood_timestep(
        db=db,
        simulation_id=simulation_id,
        timestep_index=next_timestep_index,
        rainfall_by_zone=rainfall_by_zone,
        duration_hours=simulation.timestep_interval_minutes / 60,
    )

    return True