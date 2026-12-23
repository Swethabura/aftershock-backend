from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Road


async def get_all_roads(db: AsyncSession):
    result = await db.execute(
        select(Road).order_by(Road.id)
    )

    return result.scalars().all()
