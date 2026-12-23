from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.flood_simulation import persist_flood_timestep


async def run_flood_simulation(
    db: AsyncSession,
    rainfall_schedule: list[dict[str, float]],
    duration_hours: float = 0.25
) -> dict:
    
    simulation_id = uuid4()
    previous_water_depths = {}
    all_assessments = []
    
    for timestep_index, rainfall_by_zone in enumerate(rainfall_schedule):
        
        result = await persist_flood_timestep(
            db=db,
            simulation_id=simulation_id,
            timestep_index=timestep_index,
            rainfall_by_zone=rainfall_by_zone,
            previous_water_depths=previous_water_depths,
            duration_hours=duration_hours
        )
        
        previous_water_depths = result['water_depths']
        
        all_assessments.extend(result["assessments"])
        
    return {
        "simulation_id": str(simulation_id),
        "total_timesteps": len(rainfall_schedule),
        "total_assessments": len(all_assessments),
        "final_water_depths": previous_water_depths,
        "assessments": all_assessments,
    }