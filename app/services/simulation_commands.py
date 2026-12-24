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