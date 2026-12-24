from app.schemas.weather import (
    HourlyRainfallResponse,
    WeatherRainfallResponse,
)
from app.services.weather_client import fetch_hourly_rainfall


async def get_hourly_rainfall() -> WeatherRainfallResponse:
    weather_data = await fetch_hourly_rainfall()

    return WeatherRainfallResponse(
        latitude=weather_data["latitude"],
        longitude=weather_data["longitude"],
        timezone=weather_data["timezone"],
        hourly=HourlyRainfallResponse(
            time=weather_data["hourly"]["time"],
            precipitation=weather_data["hourly"]["precipitation"],
        ),
    )
