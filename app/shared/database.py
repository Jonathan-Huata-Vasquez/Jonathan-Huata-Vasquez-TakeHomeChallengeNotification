from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.shared.config import get_settings

engine = create_async_engine(get_settings().database_url, echo = True)

async_session = async_sessionmaker(engine, expire_on_commit=False) 

# --- Pieza 3: la dependencia (una función + un alias) ---
async def get_session():
    async with async_session() as session:
        yield session
    
    
SessionDep = Annotated[AsyncSession,Depends(get_session)]