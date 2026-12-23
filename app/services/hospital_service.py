from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.facilities import Hospital


async def get_all_hospitals(db: AsyncSession):
    result = await db.execute(
        select(Hospital).order_by(Hospital.id)
    )
    
    return result.scalars().all()