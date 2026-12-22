from fastapi import APIRouter

from app.core.responses import success_response

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check():
    return success_response(
        message="AFTERSHOCK API is healthy", data={"status": "healthy"}
    )
