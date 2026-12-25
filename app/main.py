from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes.ai import router as ai_router
from app.api.routes.health import router as health_router
from app.api.routes.hospitals import router as hospital_router
from app.api.routes.incidents import router as incidents_router
from app.api.routes.intelligence import router as intelligence_router
from app.api.routes.map import router as map_router
from app.api.routes.roads import router as roads_router
from app.api.routes.shelters import router as shelters_router
from app.api.routes.simulations import router as simulations_router
from app.api.routes.weather import router as weather_router
from app.api.routes.zones import router as zone_router
from app.core.config import settings
from app.core.exceptions import AppException
from app.core.logging import setup_logging

setup_logging()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered crisis intelligence and response platform",
)


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.message,
            "error_code": exc.error_code,
            "details": exc.details,
        },
    )

app.include_router(health_router)
app.include_router(zone_router, prefix="/api")
app.include_router(hospital_router, prefix="/api")
app.include_router(shelters_router, prefix="/api")
app.include_router(roads_router, prefix="/api")
app.include_router(map_router, prefix="/api")
app.include_router(simulations_router, prefix="/api")
app.include_router(weather_router, prefix="/api")
app.include_router(intelligence_router, prefix="/api")
app.include_router(incidents_router, prefix="/api")
app.include_router(ai_router, prefix="/api")