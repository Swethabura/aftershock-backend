import httpx


OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

HYDERABAD_LATITUDE = 17.385
HYDERABAD_LONGITUDE = 78.4867

async def fetch_hourly_rainfall() -> dict:
    params = {
        "latitude": HYDERABAD_LATITUDE,
        "longitude": HYDERABAD_LONGITUDE,
        "hourly": "precipitation",
        "forecast_hours": 6,
        "timezone": "Asia/Kolkata"
    }
    
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(
            OPEN_METEO_URL,
            params=params
        )
        
        response.raise_for_status()
        return response.json()