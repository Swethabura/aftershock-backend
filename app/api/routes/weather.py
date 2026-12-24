from fastapi import APIRouter, HTTPException

from app.core.responses import success_response
from app.services.weather_queries import get_hourly_rainfall

router = APIRouter(prefix="/weather", tags=["Weather"])


@router.get("/rainfall", response_model=dict)
async def get_rainfall():
    try:
        rainfall = await get_hourly_rainfall()

        return success_response(
            message="Hourly rainfall forecast retrieved successfully",
            data=rainfall.model_dump(),
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve rainfall forecast",
        ) from exc
