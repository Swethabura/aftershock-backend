from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import success_response
from app.database.session import get_db
from app.schemas.simulation import (
    SimulationCreateRequest,
    SimulationDetailResponse,
    SimulationRunResponse,
)
from app.services.flood_runner import run_flood_simulation
from app.services.simulation_commands import create_simulation, stop_simulation
from app.services.simulation_queries import get_all_simulations, get_simulation_by_id

router = APIRouter(prefix="/simulations", tags=["Simulations"])


@router.get("", response_model=dict)
async def list_simulations(db: AsyncSession = Depends(get_db)):
    simulations = await get_all_simulations(db)

    return success_response(
        message="Simulations retrieved successfully",
        data=[
            SimulationRunResponse.model_validate(simulation).model_dump()
            for simulation in simulations
        ],
        meta={"total": len(simulations)},
    )


@router.get("/{simulation_id}", response_model=dict)
async def retrieve_simulation(
    simulation_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    simulation = await get_simulation_by_id(db, simulation_id)

    if simulation is None:
        raise HTTPException(status_code=404, detail="Simulation not found")

    return success_response(
        message="Simulation retrieved successfully",
        data=SimulationDetailResponse.model_validate(simulation).model_dump(),
    )


@router.post("", response_model=dict, status_code=201)
async def create_new_simulation(
    payload: SimulationCreateRequest,
    db: AsyncSession = Depends(get_db),
):
    simulation = await create_simulation(
        db=db,
        timestep_interval_minutes=payload.timestep_interval_minutes,
    )

    return success_response(
        message="Simulation started successfully",
        data=SimulationRunResponse.model_validate(simulation).model_dump(),
    )
    
@router.post("/{simulation_id}/stop", response_model=dict)
async def stop_existing_simulation(
    simulation_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    simulation = await stop_simulation(db, simulation_id)

    if simulation is None:
        raise HTTPException(
            status_code=404,
            detail="Simulation not found",
        )

    return success_response(
        message="Simulation stopped successfully",
        data=SimulationRunResponse.model_validate(simulation).model_dump(),
    )