from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import success_response
from app.database.session import get_db
from app.schemas.zone import ZoneResponse
from app.services.zone_service import get_all_zones


router = APIRouter(prefix="/zones", tags=["Zones"])


@router.get("", response_model=dict)
async def list_zones(db: AsyncSession = Depends(get_db)) -> ZoneResponse:
    zones = await get_all_zones(db)

    return success_response(
        message="City zones retrieved successfully",
        data=[ZoneResponse.model_validate(zone).model_dump() for zone in zones],
        meta={"total": len(zones)},
    )
