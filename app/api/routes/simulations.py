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
async def create_simulation(
    payload: SimulationCreateRequest,
    db: AsyncSession = Depends(get_db)
):
    try:
        result = await run_flood_simulation(
            db=db,
            rainfall_schedule=[
                timestep.rainfall_by_zone
                for timestep in payload.rainfall_schedule
            ],
            duration_hours=payload.duration_minutes / 60
        )
        
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )
        
    return success_response(
        message="Simulation created successfully",
        data=result
    )