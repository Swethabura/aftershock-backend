
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Shelter


async def get_all_shelters(db: AsyncSession):
    result = await db.execute(
        select(Shelter).order_by(Shelter.id)
    )

    return result.scalars().all()
