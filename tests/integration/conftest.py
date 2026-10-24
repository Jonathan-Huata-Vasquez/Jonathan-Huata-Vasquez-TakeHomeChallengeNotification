import os

from sqlalchemy import text

# Test database (db_test in docker-compose.yml): local and disposable, so its
# credentials are intentionally written here. Override with TEST_DATABASE_URL.
os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://test:test@localhost:5433/notifications_test",
)

from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

import app.main.models  # noqa: F401
from app.channels import simulation
from app.main.factory import create_app
from app.shared.database import Base, engine


@pytest_asyncio.fixture(scope="session", autouse=True)
async def prepare_database() -> AsyncIterator[None]:
    if engine.url.database != "notifications_test":
        raise RuntimeError(f"Refusing to reset non-test database: {engine.url.database}")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    yield
    
    await engine.dispose()


@pytest_asyncio.fixture
async def client() -> AsyncIterator[AsyncClient]:
    app = create_app()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client


@pytest.fixture(autouse=True)
def no_simulated_delay(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(simulation, "SIMULATED_DELAY_SECONDS", 0)


@pytest_asyncio.fixture(autouse=True)
async def clean_database() -> None:
    table_names = ", ".join(table.name for table in Base.metadata.sorted_tables)
    async with engine.begin() as conn:
        await conn.execute(text(f"TRUNCATE TABLE {table_names} CASCADE"))

async def register_and_login(client: AsyncClient, email: str) -> dict[str, str]:
    credentials = {"email": email, "password": "Password123!"}
    await client.post("/auth/register", json=credentials)
    response = await client.post("/auth/login", json=credentials)
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest_asyncio.fixture
async def auth_headers(client: AsyncClient) -> dict[str, str]:
    return await register_and_login(client, "owner@example.com")


@pytest_asyncio.fixture
async def other_auth_headers(client: AsyncClient) -> dict[str, str]:
    return await register_and_login(client, "other@example.com")

