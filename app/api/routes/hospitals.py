from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import success_response
from app.database.session import get_db
from app.schemas.hospital import HospitalResponse
from app.services.hospital_service import get_all_hospitals

router = APIRouter(prefix="/hospitals", tags=["Hospitals"])


@router.get("", response_model=dict)
async def list_hospitals(db: AsyncSession = Depends(get_db)) -> HospitalResponse:
    hospitals = await get_all_hospitals(db)

    return success_response(
        message="Hospitals retrieved successfully",
        data=[
            HospitalResponse.model_validate(hospital).model_dump()
            for hospital in hospitals
        ],
        meta={"total": len(hospitals)},
    )
