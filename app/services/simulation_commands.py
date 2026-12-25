from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import SimulationRun


async def create_simulation(
    db: AsyncSession,
    timestep_interval_minutes: int = 15,
) -> SimulationRun:
    simulation = SimulationRun(
        status="RUNNING",
        timestep_interval_minutes=timestep_interval_minutes,
    )

    db.add(simulation)
    await db.commit()
    await db.refresh(simulation)

    return simulation

async def stop_simulation(
    db: AsyncSession,
    simulation_id: UUID,
) -> SimulationRun | None:
    result = await db.execute(
        select(SimulationRun).where(
            SimulationRun.id == simulation_id
        )
    )

    simulation = result.scalar_one_or_none()

    if simulation is None:
        return None

    if simulation.status != "RUNNING":
        return simulation

    simulation.status = "STOPPED"
    simulation.completed_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(simulation)

    return simulation