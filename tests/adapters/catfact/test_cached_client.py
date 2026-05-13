from http import HTTPStatus

import pytest
from asyncly.srvmocker import (
    ContentResponse,
    JsonResponse,
    MockService,
    SequenceResponse,
)

from catfact_service.adapters.catfact.cached import CachedCatFactClient
from catfact_service.adapters.catfact.client import CatFactClient


@pytest.fixture
def cached_catfact_client(catfact_client: CatFactClient) -> CachedCatFactClient:
    return CachedCatFactClient(client=catfact_client, ttl=3600, stale_on_failure=True)


async def test_cached_client__cache_hit_uses_one_upstream_call(
    catfact_service: MockService,
    cached_catfact_client: CachedCatFactClient,
):
    catfact_service.register("get_fact", JsonResponse({"fact": "f", "length": 1}))

    fact1, stale1 = await cached_catfact_client.get_random_fact()
    fact2, stale2 = await cached_catfact_client.get_random_fact()

    assert not stale1 and not stale2
    assert fact1 == fact2
    catfact_service.assert_called("get_fact", times=1)


async def test_cached_client__falls_back_to_stale_on_upstream_failure(
    catfact_service: MockService,
    cached_catfact_client: CachedCatFactClient,
):
    # First call succeeds, populates last_known
    catfact_service.register("get_fact", JsonResponse({"fact": "first", "length": 5}))
    first_fact, first_stale = await cached_catfact_client.get_random_fact()
    assert first_fact.fact == "first"
    assert not first_stale

    # Re-register with permanent failure; expire cache by directly tampering
    cached_catfact_client._stored = None
    catfact_service.register(
        "get_fact",
        SequenceResponse(
            [ContentResponse(status=HTTPStatus.SERVICE_UNAVAILABLE)] * 3,
            on_exhausted="cycle",
        ),
    )

    second_fact, second_stale = await cached_catfact_client.get_random_fact()
    assert second_fact.fact == "first"  # stale fallback
    assert second_stale
