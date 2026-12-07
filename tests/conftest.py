import os
dotenv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env.test')
import asyncio
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from app.core.settings import settings
from app.database.models import Base
import app.utils.uow as uow

engine_test = create_async_engine(settings.DATABASE_URL, poolclass=NullPool)

def override_session_maker():
    return async_sessionmaker(autocommit=False, bind=engine_test, expire_on_commit=False, class_=AsyncSession)

uow.get_session_maker = override_session_maker

@pytest.fixture(autouse=True, scope="session")
async def prepare_database():
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture(scope="session")
def event_loop(request):
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()
