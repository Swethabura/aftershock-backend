
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import success_response
from app.database.session import get_db
from app.schemas.road import RoadResponse
from app.services.road_service import get_all_roads

router = APIRouter(
    prefix="/roads",
    tags=["Roads"]
)


@router.get("")
async def list_roads(
    db: AsyncSession = Depends(get_db)
):
    roads = await get_all_roads(db)

    return success_response(
        message="Roads retrieved successfully",
        data=[
            RoadResponse.model_validate(road).model_dump()
            for road in roads
        ],
        meta={"total": len(roads)}
    )
