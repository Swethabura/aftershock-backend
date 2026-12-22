import asyncio

from sqlalchemy import text

from app.database.session import engine


async def reset_city_zones():
    async with engine.begin() as connection:
        await connection.execute(
            text("DROP TABLE city_zones")
        )

    print("City zones table removed successfully.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(reset_city_zones())