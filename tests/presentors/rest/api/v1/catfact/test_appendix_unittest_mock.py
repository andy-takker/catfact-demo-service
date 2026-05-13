"""
Appendix: unittest.mock as the degenerate fallback to Level 1.

If you don't have a DI container, you can patch the client method directly.
This is what we tell readers to AVOID when a DI container is available — it
couples the test to internal class structure and isn't the production-grade
"override one provider" pattern dishka enables.

Kept here for completeness and as a reference point for the article.
"""

from http import HTTPStatus
from unittest.mock import AsyncMock, patch

from httpx import AsyncClient

from catfact_service.adapters.catfact.cached import CachedCatFactClient
from catfact_service.domains.entities.catfact import CatFact


async def test_appendix__patch_method_directly(rest_client: AsyncClient):
    with patch.object(
        CachedCatFactClient,
        "get_random_fact",
        new=AsyncMock(return_value=(CatFact(fact="patched", length=7), False)),
    ):
        resp = await rest_client.get("/api/v1/catfact/daily-fact")

    assert resp.status_code == HTTPStatus.OK
    assert resp.json()["fact"] == "patched"
