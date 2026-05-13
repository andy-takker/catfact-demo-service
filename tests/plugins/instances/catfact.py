from collections.abc import AsyncIterator

import aiohttp
import pytest
from asyncly.srvmocker import MockRoute, MockService, start_service
from yarl import URL

from catfact_service.adapters.catfact.client import CatFactClient
from catfact_service.adapters.catfact.config import CatFactConfig


@pytest.fixture
async def catfact_service() -> AsyncIterator[MockService]:
    routes = [MockRoute("GET", "/fact", "get_fact")]
    async with start_service(routes=routes) as service:
        yield service


@pytest.fixture
def catfact_url(catfact_service: MockService) -> URL:
    return catfact_service.url


@pytest.fixture
async def aiohttp_session() -> AsyncIterator[aiohttp.ClientSession]:
    async with aiohttp.ClientSession() as session:
        yield session


@pytest.fixture
def catfact_client(
    catfact_config: CatFactConfig,
    aiohttp_session: aiohttp.ClientSession,
) -> CatFactClient:
    return CatFactClient(config=catfact_config, session=aiohttp_session)
