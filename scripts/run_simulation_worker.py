import asyncio

from app.services.simulation_scheduler import run_scheduler

if __name__ == "__main__":
    asyncio.run(run_scheduler())