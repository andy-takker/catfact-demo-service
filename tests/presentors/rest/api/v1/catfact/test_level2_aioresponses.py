"""
Level 2: aioresponses — patches aiohttp.ClientSession._request.
No real socket. Fast and convenient for happy-path counts and URL checks.
CANNOT verify real timeout behavior or actual backoff timing.
"""

from http import HTTPStatus

import pytest
from aioresponses import aioresponses
from httpx import AsyncClient

from catfact_service.adapters.catfact.config import CatFactConfig


@pytest.fixture
def catfact_config() -> CatFactConfig:
    return CatFactConfig(
        url="https://catfact.ninja",
        timeout=1.0,
        retry_attempts=3,
        backoff_multiplier=0.1,
        backoff_max=2.0,
    )


@pytest.fixture
async def catfact_service():
    """Disable the srvmocker fixture for this file."""
    yield None


async def test_anchor__retry_503_503_200__returns_fresh_and_caches(
    rest_client: AsyncClient,
):
    with aioresponses() as m:
        m.get("https://catfact.ninja/fact", status=503)
        m.get("https://catfact.ninja/fact", status=503)
        m.get(
            "https://catfact.ninja/fact",
            payload={"fact": "Cats sleep a lot.", "length": 17},
        )

        resp = await rest_client.get("/api/v1/catfact/daily-fact")

    assert resp.status_code == HTTPStatus.OK
    assert resp.json() == {"fact": "Cats sleep a lot.", "length": 17, "stale": False}
    # Anchor count assertion — but note we CANNOT verify whether the
    # ~0.1s and ~0.2s waits between attempts actually happened.
    # aioresponses patches the transport; tenacity's sleep is real,
    # but there's no socket to observe latency on.


async def test_showcase__request_uses_correct_url(rest_client: AsyncClient):
    with aioresponses() as m:
        m.get(
            "https://catfact.ninja/fact",
            payload={"fact": "ok", "length": 2},
        )

        resp = await rest_client.get("/api/v1/catfact/daily-fact")

        assert resp.status_code == HTTPStatus.OK
        # aioresponses records calls in m.requests
        called_urls = [str(call_key[1]) for call_key in m.requests.keys()]
        assert "https://catfact.ninja/fact" in called_urls
