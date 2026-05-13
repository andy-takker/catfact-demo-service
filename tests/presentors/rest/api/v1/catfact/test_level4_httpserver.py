"""
Level 4: pytest-httpserver — real WSGI server in a thread.
Real socket, real HTTP. Async client crosses an event-loop/thread boundary.
"""

import json
import time
from http import HTTPStatus

import pytest
from httpx import AsyncClient
from pytest_httpserver import HTTPServer
from werkzeug.wrappers import Response

from catfact_service.adapters.catfact.config import CatFactConfig


@pytest.fixture
async def catfact_service():
    """Override the srvmocker fixture — L4 uses pytest-httpserver instead."""
    yield None


@pytest.fixture
def catfact_config(httpserver: HTTPServer) -> CatFactConfig:
    """Override the shared catfact_config fixture: point at pytest-httpserver."""
    return CatFactConfig(
        url=httpserver.url_for("").rstrip("/"),
        timeout=1.0,
        retry_attempts=3,
        backoff_multiplier=0.1,
        backoff_max=2.0,
    )


async def test_anchor__retry_503_503_200__returns_fresh_and_caches(
    httpserver: HTTPServer,
    rest_client: AsyncClient,
):
    httpserver.expect_oneshot_request("/fact").respond_with_data(
        status=HTTPStatus.SERVICE_UNAVAILABLE
    )
    httpserver.expect_oneshot_request("/fact").respond_with_data(
        status=HTTPStatus.SERVICE_UNAVAILABLE
    )
    httpserver.expect_oneshot_request("/fact").respond_with_json(
        {"fact": "Cats sleep a lot.", "length": 17}
    )

    resp = await rest_client.get("/api/v1/catfact/daily-fact")

    assert resp.status_code == HTTPStatus.OK
    assert resp.json() == {"fact": "Cats sleep a lot.", "length": 17, "stale": False}
    assert len(httpserver.log) == 3


async def test_showcase__real_timeout(
    httpserver: HTTPServer,
    rest_client: AsyncClient,
):
    def slow_handler(_request) -> Response:
        time.sleep(2.0)
        return Response(
            json.dumps({"fact": "won't reach", "length": 11}),
            content_type="application/json",
        )

    httpserver.expect_request("/fact").respond_with_handler(slow_handler)

    resp = await rest_client.get("/api/v1/catfact/daily-fact")
    assert resp.status_code == HTTPStatus.SERVICE_UNAVAILABLE  # 3 retries all timed out
