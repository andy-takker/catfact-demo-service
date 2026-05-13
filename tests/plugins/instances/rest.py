from collections.abc import AsyncIterator

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from catfact_service.config import Config
from catfact_service.presentors.rest.app_factory import create_app


@pytest.fixture
def app(config: Config) -> FastAPI:
    return create_app(config=config)


@pytest.fixture
async def rest_client(app: FastAPI) -> AsyncIterator[AsyncClient]:
    # raise_app_exceptions=False: Starlette 1.x always re-raises after sending
    # the 500 response; with True (the default) ASGITransport would propagate
    # that re-raise as a raw exception instead of returning the 500 response.
    # Setting False lets us assert on HTTP status codes in tests.
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
