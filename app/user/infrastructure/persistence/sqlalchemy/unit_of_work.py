from sqlalchemy.ext.asyncio import AsyncSession

from app.user.application.commands.ports.unit_of_work import UnitOfWork


class SQLAlchemyUnitOfWork(UnitOfWork):
    def __init__(self, session: AsyncSession):
        self._session = session
        super().__init__()

    async def commit(self) -> None:
        await self._session.commit()
