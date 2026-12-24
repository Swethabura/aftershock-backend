from pydantic import BaseModel


class HourlyRainfallResponse(BaseModel):
    time: list[str]
    precipitation: list[float | None]
    
class WeatherRainfallResponse(BaseModel):
    latitude: float
    longitude: float
    timezone: str
    hourly: HourlyRainfallResponse