
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import success_response
from app.database.session import get_db
from app.services.map_service import get_city_map_data

router = APIRouter(
    prefix="/map",
    tags=["Map"]
)


@router.get("")
async def get_city_map(
    db: AsyncSession = Depends(get_db)
):
    map_data = await get_city_map_data(db)

    return success_response(
        message="City map data retrieved successfully",
        data=map_data,
        meta=map_data["counts"],
    )
