from typing import Protocol

from catfact_service.domains.entities.catfact import CatFact


class ICatFactClient(Protocol):
    async def get_random_fact(self) -> tuple[CatFact, bool]:
        """Returns (fact, is_stale). is_stale=True when the implementation
        served from a fallback (e.g., stale cache) rather than fresh data."""
        ...
