import asyncio

from sqlalchemy import text

from app.database.session import engine


async def test_connection():
    async with engine.connect() as connection:
        result = await connection.execute(text("SELECT 1"))
        print("Database connection successful:", result.scalar())
        
        result = await connection.execute(text("SELECT PostGIS_Full_Version()"))
        print("PostGIS version:", result.scalar())
        
    await engine.dispose()
    
if __name__== "__main__":
    asyncio.run(test_connection())