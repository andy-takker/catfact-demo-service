"""
Level 5: asyncly.srvmocker — real aiohttp TestServer in the same event loop.
The most realistic level on the ladder for async stacks.
"""

from http import HTTPStatus

import aiohttp
from asyncly.srvmocker import (
    ContentResponse,
    JsonResponse,
    Match,
    MockRoute,
    MockService,
    RawResponse,
    SequenceResponse,
    start_service,
)
from asyncly.srvmocker.responses.timeout import LatencyResponse
from httpx import AsyncClient

# === ANCHOR (mirrored in every test_levelN_*.py) ============================


async def test_anchor__retry_503_503_200__returns_fresh_and_caches(
    catfact_service: MockService,
    rest_client: AsyncClient,
):
    catfact_service.register(
        "get_fact",
        SequenceResponse(
            [
                ContentResponse(status=HTTPStatus.SERVICE_UNAVAILABLE),
                ContentResponse(status=HTTPStatus.SERVICE_UNAVAILABLE),
                JsonResponse({"fact": "Cats sleep a lot.", "length": 17}),
            ]
        ),
    )

    resp = await rest_client.get("/api/v1/catfact/daily-fact")

    assert resp.status_code == HTTPStatus.OK
    assert resp.json() == {"fact": "Cats sleep a lot.", "length": 17, "stale": False}
    catfact_service.assert_called("get_fact", times=3)


# === SHOWCASE: things only L5 can verify well ==============================


async def test_showcase__real_timeout_via_latency_response(
    catfact_service: MockService,
    rest_client: AsyncClient,
):
    catfact_service.register(
        "get_fact",
        LatencyResponse(
            wrapped=JsonResponse({"fact": "won't reach", "length": 11}),
            latency=2.0,
        ),
    )

    resp = await rest_client.get("/api/v1/catfact/daily-fact")
    # client timeout=1.0, retries=3 — all three time out, 503 returned
    assert resp.status_code == 503
    catfact_service.assert_called("get_fact", times=3)


async def test_showcase__malformed_json_via_raw_response(
    catfact_service: MockService,
    rest_client: AsyncClient,
):
    catfact_service.register(
        "get_fact",
        RawResponse(
            body=b'{"fact": "truncated',  # missing closing brace + quote
            headers={"Content-Type": "application/json"},
        ),
    )

    resp = await rest_client.get("/api/v1/catfact/daily-fact")
    # tenacity does NOT retry on parse errors — msgspec.DecodeError is a
    # subclass of ValueError, which is NOT in the retriable exception list
    # (aiohttp.ClientError, asyncio.TimeoutError, _UpstreamError). The decode
    # error propagates past the except clause in get_random_fact() and up
    # through the endpoint to FastAPI, which converts it to a 500 response.
    # Note: ASGITransport uses raise_app_exceptions=False so we observe the
    # HTTP response rather than having Starlette 1.x's unconditional re-raise
    # bubble out as a raw exception.
    assert resp.status_code == HTTPStatus.INTERNAL_SERVER_ERROR


async def test_showcase__assert_request_user_agent(
    catfact_service: MockService,
    rest_client: AsyncClient,
):
    catfact_service.register("get_fact", JsonResponse({"fact": "ok", "length": 2}))

    await rest_client.get("/api/v1/catfact/daily-fact")

    last = catfact_service.last_call("get_fact")
    # RequestHistory.request is an aiohttp.web.Request; headers live there.
    ua = last.request.headers.get("User-Agent", "")
    assert "Python/" in ua or "aiohttp" in ua.lower()


async def test_showcase__match_conditional_response():
    """A standalone mock service with two Match-conditional routes
    demonstrates Match. Not used by the daily-fact endpoint directly
    (that one only sends GET /fact with no body), so we exercise Match
    against a separate mock service."""
    routes = [
        MockRoute(
            "POST",
            "/echo",
            "premium",
            match=Match(headers={"X-Plan": "premium"}),
        ),
        MockRoute("POST", "/echo", "free"),  # fallback last
    ]
    async with start_service(routes=routes) as service:
        service.register("premium", JsonResponse({"plan": "premium"}))
        service.register("free", JsonResponse({"plan": "free"}))

        async with aiohttp.ClientSession() as s:
            r1 = await (
                await s.post(
                    service.url / "echo", headers={"X-Plan": "premium"}, json={}
                )
            ).json()
            r2 = await (await s.post(service.url / "echo", json={})).json()
        assert r1 == {"plan": "premium"}
        assert r2 == {"plan": "free"}
