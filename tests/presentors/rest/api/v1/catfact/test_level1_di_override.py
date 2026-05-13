"""
Level 1: dishka DI override — replace ICatFactClient at the DI boundary.
No HTTP at all. Tests use-case orchestration and endpoint plumbing.
Cannot verify retry timing, real timeouts, or any HTTP-level behavior.

Each test needs a different StubCatFactClient, so we build a dedicated
FastAPI app per test instead of using the shared rest_client fixture from
tests/plugins/instances/rest.py — that fixture wires the production
CatFactProvider, which is exactly what L1 is replacing.
"""

from collections.abc import Sequence
from http import HTTPStatus

from httpx import ASGITransport, AsyncClient

from catfact_service.application.exceptions import CatFactUnavailable
from catfact_service.config import Config
from catfact_service.domains.entities.catfact import CatFact
from catfact_service.domains.interfaces.clients.catfact import ICatFactClient
from catfact_service.presentors.rest.app_factory import create_app


class StubCatFactClient:
    """Implements ICatFactClient with a programmable sequence of outcomes."""

    def __init__(self, sequence: Sequence[tuple[CatFact, bool] | Exception]):
        self._sequence = list(sequence)
        self.call_count = 0

    async def get_random_fact(self) -> tuple[CatFact, bool]:
        self.call_count += 1
        item = self._sequence.pop(0) if self._sequence else CatFactUnavailable()
        if isinstance(item, Exception):
            raise item
        return item


async def test_anchor__retry_503_503_200__returns_fresh_and_caches(config: Config):
    """
    Vyrozhdennyi: the fake doesn't go through tenacity, so '3 attempts on 503'
    is unobservable here. We verify what L1 CAN verify: given a successful
    client result, the endpoint returns it correctly. The article calls
    this honestly — L1 is for orchestration tests, not HTTP behavior.
    """
    stub = StubCatFactClient(
        sequence=[(CatFact(fact="Cats sleep a lot.", length=17), False)]
    )
    app = create_app(config=config, context_overrides={ICatFactClient: stub})

    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False),
        base_url="http://t",
    ) as c:
        resp = await c.get("/api/v1/catfact/daily-fact")

    assert resp.status_code == HTTPStatus.OK
    assert resp.json() == {
        "fact": "Cats sleep a lot.",
        "length": 17,
        "stale": False,
    }
    assert stub.call_count == 1  # NOT 3 — retries live in the real client


async def test_showcase__fallback_to_stale_marks_response_stale(config: Config):
    """The fake reports is_stale=True; verify the endpoint propagates it."""
    stub = StubCatFactClient(
        sequence=[(CatFact(fact="yesterday's fact", length=16), True)]
    )
    app = create_app(config=config, context_overrides={ICatFactClient: stub})

    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False),
        base_url="http://t",
    ) as c:
        resp = await c.get("/api/v1/catfact/daily-fact")

    assert resp.status_code == HTTPStatus.OK
    assert resp.json() == {
        "fact": "yesterday's fact",
        "length": 16,
        "stale": True,
    }


async def test_showcase__returns_503_when_client_raises_unavailable(config: Config):
    stub = StubCatFactClient(sequence=[CatFactUnavailable()])
    app = create_app(config=config, context_overrides={ICatFactClient: stub})

    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False),
        base_url="http://t",
    ) as c:
        resp = await c.get("/api/v1/catfact/daily-fact")

    assert resp.status_code == HTTPStatus.SERVICE_UNAVAILABLE
