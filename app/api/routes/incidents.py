from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import success_response
from app.database.session import get_db
from app.services.incident_queries import get_latest_simulation_incidents

router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.get("", response_model=dict)
async def list_incidents(db: AsyncSession = Depends(get_db)):
    incidents = await get_latest_simulation_incidents(db)

    if incidents is None:
        raise HTTPException(
            status_code=404,
            detail="No simulation data available",
        )

    return success_response(
        message="Incidents retrieved successfully",
        data=incidents,
    )