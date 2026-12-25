from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import success_response
from app.database.session import get_db
from app.services.flood_intelligence import get_flood_intelligence

router = APIRouter(
    prefix="/intelligence",
    tags=["Flood Intelligence"],
)


@router.get("/flood", response_model=dict)
async def get_latest_flood_intelligence(
    db: AsyncSession = Depends(get_db),
):
    intelligence = await get_flood_intelligence(db)

    if intelligence is None:
        raise HTTPException(
            status_code=404,
            detail="No flood simulation data available",
        )

    return success_response(
        message="Flood intelligence retrieved successfully",
        data=intelligence,
    )