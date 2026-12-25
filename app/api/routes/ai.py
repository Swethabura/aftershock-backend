from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.responses import success_response
from app.database.session import get_db
from app.services.ai_analysis import analyze_flood_situation

router = APIRouter(prefix="/ai", tags=["AI Analysis"])


@router.get("/flood-summary", response_model=dict)
async def get_ai_flood_summary(db: AsyncSession = Depends(get_db)):
    try:
        analysis = await analyze_flood_situation(db)

        if analysis is None:
            raise HTTPException(
                status_code=404,
                detail="No flood simulation data available",
            )

        return success_response(
            message="AI flood analysis generated successfully",
            data={"analysis": analysis},
        )

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"AI analysis service failed: {str(exc)}",
        ) from exc
