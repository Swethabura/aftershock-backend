from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.city import CityZone


async def get_all_zones(db: AsyncSession):
    result = await db.execute(
        select(CityZone).order_by(CityZone.id)
    )
    
    return result.scalars().all()