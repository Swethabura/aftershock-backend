from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CityZone, FloodAssessment, SimulationZoneState
from app.services.incident_detection import update_flood_incidents
from app.simulation.flood import simulate_flood_timestep


async def persist_flood_timestep(
    db: AsyncSession,
    simulation_id: UUID,
    timestep_index: int,
    rainfall_by_zone: dict[str, float],
    duration_hours: float,
) -> dict:

    # 1. Retrieve all zones
    zone_result = await db.execute(select(CityZone.id, CityZone.code))

    zone_id_by_code = {code: zone_id for zone_id, code in zone_result.all()}

    # 2. Retrieve the latest state for this simulation
    state_result = await db.execute(
        select(SimulationZoneState).where(
            SimulationZoneState.simulation_id == simulation_id
        )
    )

    states = {state.zone_id: state for state in state_result.scalars().all()}

    previous_water_depths = {}

    for zone_code, zone_id in zone_id_by_code.items():
        state = states.get(zone_id)

        if state is None:
            previous_water_depths[zone_code] = 0.0

            if timestep_index != 0:
                raise ValueError(f"Missing initial state for {zone_code}")
        else:
            if state.last_timestep_index != timestep_index - 1:
                raise ValueError(f"Unexpected timestep for {zone_code}")

            previous_water_depths[zone_code] = state.current_water_depth_mm

    # 3. Calculate the next water levels
    result = simulate_flood_timestep(
        rainfall_by_zone=rainfall_by_zone,
        previous_water_depths=previous_water_depths,
        duration_hours=duration_hours,
    )

    # 4. Save assessments and update current states
    for assessment in result["assessments"]:
        zone_code = assessment["zone_code"]
        zone_id = zone_id_by_code[zone_code]

        db.add(
            FloodAssessment(
                simulation_id=simulation_id,
                zone_id=zone_id,
                timestep_index=timestep_index,
                rainfall_mm=assessment["rainfall_mm"],
                duration_hours=duration_hours,
                flood_depth_mm=assessment["flood_depth_mm"],
                risk_level=assessment["risk_level"],
            )
        )

        state = states.get(zone_id)

        if state is None:
            state = SimulationZoneState(
                simulation_id=simulation_id,
                zone_id=zone_id,
                current_water_depth_mm=assessment["flood_depth_mm"],
                last_timestep_index=timestep_index,
            )
            db.add(state)

        else:
            state.current_water_depth_mm = assessment["flood_depth_mm"]
            state.last_timestep_index = timestep_index

    await update_flood_incidents(
        db=db,
        simulation_id=simulation_id,
        assessments=result["assessments"],
        zone_id_by_code=zone_id_by_code,
    )

    # Commit only after processing all 8 zones
    await db.commit()

    return result
