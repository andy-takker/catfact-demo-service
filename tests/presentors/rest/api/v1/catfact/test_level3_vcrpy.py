"""
Level 3: vcrpy — record/replay cassettes.
The anchor (503-503-200) doesn't naturally fit this level: cassettes record
what really happened, and you can't get a real upstream to fail on demand.
We use vcrpy for what it's good at — golden-snapshot tests against a
recorded real response.
"""

from http import HTTPStatus

import pytest
import vcr
from httpx import AsyncClient

from catfact_service.adapters.catfact.config import CatFactConfig


@pytest.fixture
def catfact_config() -> CatFactConfig:
    """Override: point at the real catfact.ninja. vcrpy intercepts."""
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


@vcr.use_cassette(
    "tests/presentors/rest/api/v1/catfact/cassettes/daily_fact_happy.yaml"
)
async def test_showcase__golden_response_parses_correctly(
    rest_client: AsyncClient,
):
    resp = await rest_client.get("/api/v1/catfact/daily-fact")
    assert resp.status_code == HTTPStatus.OK
    assert resp.json() == {
        "fact": "A group of cats is called a clowder.",
        "length": 38,
        "stale": False,
    }
