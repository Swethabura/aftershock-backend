from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    FloodAssessment,
    SimulationRun,
    SimulationZoneState,
)


async def get_all_simulations(
    db: AsyncSession,
) -> list[SimulationRun]:

    result = await db.execute(
        select(SimulationRun).order_by(SimulationRun.started_at.desc())
    )

    return result.scalars().all()


async def get_simulation_by_id(db: AsyncSession, simulation_id: UUID) -> dict | None:

    # 1. Retrieve the simulation run
    run_result = await db.execute(
        select(SimulationRun).where(SimulationRun.id == simulation_id)
    )

    simulation = run_result.scalar_one_or_none()

    if simulation is None:
        return None

    # 2. Count completed timesteps
    timestep_result = await db.execute(
        select(func.count(func.distinct(FloodAssessment.timestep_index))).where(
            FloodAssessment.simulation_id == simulation_id
        )
    )

    total_timesteps = timestep_result.scalar_one()

    # 3. Retrieve the latest state of every zone
    state_result = await db.execute(
        select(SimulationZoneState).where(
            SimulationZoneState.simulation_id == simulation_id
        )
    )

    zone_states = list(state_result.scalars().all())

    return {
        "id": simulation.id,
        "status": simulation.status,
        "timestep_interval_minutes": (simulation.timestep_interval_minutes),
        "started_at": simulation.started_at,
        "completed_at": simulation.completed_at,
        "total_timesteps": total_timesteps,
        "zone_states": zone_states,
    }
