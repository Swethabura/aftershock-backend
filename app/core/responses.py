from typing import Any

from app.schemas.responses import SuccessResponse


def success_response(
    message: str,
    data: Any = None,
    meta: dict[str, Any] | None = None
):
    response = SuccessResponse(
        message=message,
        data=data,
        meta=meta
    )
    
    return response.model_dump()