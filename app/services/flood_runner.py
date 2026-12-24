
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CityZone, SimulationRun
from app.services.flood_simulation import persist_flood_timestep


async def run_flood_simulation(
    db: AsyncSession,
    rainfall_schedule: list[dict[str, float]],
    duration_hours: float = 0.25,
) -> dict:

    if not rainfall_schedule:
        raise ValueError("Rainfall schedule cannot be empty")
    
    # Validate rainfall data against configured city zones
    zone_result = await db.execute(
        select(CityZone.code)
    )
    
    expected_zone_codes = set(zone_result.scalars().all())
    
    if not expected_zone_codes:
        raise ValueError("No city zones are configured")
    
    for index, rainfall_by_zone in enumerate(rainfall_schedule):
        provided_zone_codes = set(rainfall_by_zone.keys())
        
        missing_zones = expected_zone_codes - provided_zone_codes
        unknown_zones = provided_zone_codes - expected_zone_codes
        
        if missing_zones or unknown_zones:
            raise ValueError(
            f"Invalid rainfall data at timestep {index}. "
            f"Missing zones: {sorted(missing_zones)}. "
            f"Unknown zones: {sorted(unknown_zones)}."
        )

    simulation_id = uuid4()

    # 1. Create the simulation run
    simulation_run = SimulationRun(
        id=simulation_id,
        status="RUNNING",
        timestep_interval_minutes=round(duration_hours * 60),
    )

    db.add(simulation_run)
    await db.commit()

    all_assessments = []
    last_result = None

    try:
        # 2. Execute each timestep using the same simulation ID
        for timestep_index, rainfall_by_zone in enumerate(rainfall_schedule):

            result = await persist_flood_timestep(
                db=db,
                simulation_id=simulation_id,
                timestep_index=timestep_index,
                rainfall_by_zone=rainfall_by_zone,
                duration_hours=duration_hours,
            )

            last_result = result
            all_assessments.extend(result["assessments"])

        # 3. Mark the complete simulation as finished
        simulation_run = await db.get(SimulationRun, simulation_id)

        simulation_run.status = "COMPLETED"
        simulation_run.completed_at = datetime.now(timezone.utc)

        await db.commit()

    except Exception:
        # 4. Mark the simulation as failed
        await db.rollback()

        simulation_run = await db.get(SimulationRun, simulation_id)

        if simulation_run is not None:
            simulation_run.status = "FAILED"
            simulation_run.completed_at = datetime.now(timezone.utc)
            await db.commit()

        raise

    return {
        "simulation_id": str(simulation_id),
        "status": "COMPLETED",
        "total_timesteps": len(rainfall_schedule),
        "total_assessments": len(all_assessments),
        "final_water_depths": last_result["water_depths"],
        "assessments": all_assessments,
    }
