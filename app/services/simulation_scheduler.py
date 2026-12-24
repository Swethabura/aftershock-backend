import asyncio
import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select

from app.database.session import AsyncSessionLocal
from app.models import FloodAssessment, SimulationRun
from app.services.simulation_worker import process_next_timestep

logger = logging.getLogger(__name__)

POLL_INTERVAL_SECONDS = 5


async def process_if_due(simulation_id):
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(SimulationRun).where(
                SimulationRun.id == simulation_id
            )
        )
        simulation = result.scalar_one_or_none()

        if simulation is None or simulation.status != "RUNNING":
            return

        last_assessment_result = await db.execute(
            select(func.max(FloodAssessment.assessed_at)).where(
                FloodAssessment.simulation_id == simulation_id
            )
        )

        last_assessed_at = last_assessment_result.scalar_one()

        # First timestep runs immediately.
        if last_assessed_at is not None:
            next_execution_at = last_assessed_at + timedelta(
                minutes=simulation.timestep_interval_minutes
            )

            if datetime.now(timezone.utc) < next_execution_at:
                return

        await process_next_timestep(db, simulation_id)

        logger.info(
            "Processed simulation timestep",
            extra={"simulation_id": str(simulation_id)},
        )


async def run_scheduler():
    logger.info("AFTERSHOCK simulation scheduler started")

    while True:
        try:
            async with AsyncSessionLocal() as db:
                result = await db.execute(
                    select(SimulationRun.id).where(
                        SimulationRun.status == "RUNNING"
                    )
                )
                simulation_ids = list(result.scalars().all())

            for simulation_id in simulation_ids:
                try:
                    await process_if_due(simulation_id)
                except Exception:
                    logger.exception(
                        "Failed to process simulation",
                        extra={"simulation_id": str(simulation_id)},
                    )

        except Exception:
            logger.exception("Simulation scheduler iteration failed")

        await asyncio.sleep(POLL_INTERVAL_SECONDS)