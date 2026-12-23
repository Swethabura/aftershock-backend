
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import success_response
from app.database.session import get_db
from app.schemas.shelter import ShelterResponse
from app.services.shelter_service import get_all_shelters

router = APIRouter(
    prefix="/shelters",
    tags=["Shelters"]
)


@router.get("")
async def list_shelters(
    db: AsyncSession = Depends(get_db)
):
    shelters = await get_all_shelters(db)

    return success_response(
        message="Shelters retrieved successfully",
        data=[
            ShelterResponse.model_validate(shelter).model_dump()
            for shelter in shelters
        ],
        meta={"total": len(shelters)}
    )
