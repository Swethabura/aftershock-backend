import asyncio

from app.services.weather_client import fetch_hourly_rainfall


async def main():
    weather_data = await fetch_hourly_rainfall()
    
    hourly_data = weather_data["hourly"]
    
    times = hourly_data["time"]
    precipitation = hourly_data['precipitation']
    
    print("Location:", weather_data["latitude"], weather_data["longitude"])
    print("Timezone:", weather_data["timezone"])
    print("\nHourly rainfall forecast:")
    
    for time, rainfall in zip(times, precipitation):
        print(f"{time} -> {rainfall} mm")
    
    
if __name__ == "__main__":
    asyncio.run(main())