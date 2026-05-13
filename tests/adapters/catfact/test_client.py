from http import HTTPStatus

import pytest
from asyncly.srvmocker import (
    ContentResponse,
    JsonResponse,
    MockService,
    SequenceResponse,
)
from asyncly.srvmocker.responses.timeout import LatencyResponse

from catfact_service.adapters.catfact.client import CatFactClient
from catfact_service.application.exceptions import CatFactUnavailable
from catfact_service.domains.entities.catfact import CatFact


async def test_get_random_fact__happy_path(
    catfact_service: MockService,
    catfact_client: CatFactClient,
):
    catfact_service.register(
        "get_fact",
        JsonResponse({"fact": "Cats sleep 70% of their lives.", "length": 32}),
    )

    fact, is_stale = await catfact_client.get_random_fact()

    assert fact == CatFact(fact="Cats sleep 70% of their lives.", length=32)
    assert not is_stale
    catfact_service.assert_called("get_fact", times=1)


async def test_get_random_fact__retries_on_503_then_succeeds(
    catfact_service: MockService,
    catfact_client: CatFactClient,
):
    catfact_service.register(
        "get_fact",
        SequenceResponse(
            [
                ContentResponse(status=HTTPStatus.SERVICE_UNAVAILABLE),
                ContentResponse(status=HTTPStatus.SERVICE_UNAVAILABLE),
                JsonResponse(
                    {"fact": "Cats have five toes on the front paws.", "length": 38}
                ),
            ]
        ),
    )

    fact, is_stale = await catfact_client.get_random_fact()

    assert fact.fact == "Cats have five toes on the front paws."
    assert is_stale is False
    catfact_service.assert_called("get_fact", times=3)


async def test_get_random_fact__timeouts_exhaust_retries_then_raises(
    catfact_service: MockService,
    catfact_client: CatFactClient,
):
    catfact_service.register(
        "get_fact",
        LatencyResponse(
            wrapped=JsonResponse({"fact": "won't reach", "length": 11}),
            latency=2.0,
        ),
    )

    with pytest.raises(CatFactUnavailable):
        await catfact_client.get_random_fact()

    catfact_service.assert_called("get_fact", times=3)
