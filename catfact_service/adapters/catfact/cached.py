import time

from catfact_service.application.exceptions import CatFactUnavailable
from catfact_service.domains.entities.catfact import CatFact
from catfact_service.domains.interfaces.clients.catfact import ICatFactClient


class CachedCatFactClient:
    def __init__(
        self,
        client: ICatFactClient,
        ttl: int,
        stale_on_failure: bool = True,
    ):
        self._client = client
        self._ttl = ttl
        self._stale_on_failure = stale_on_failure
        self._stored: tuple[CatFact, float] | None = None
        self._last_known: CatFact | None = None

    async def get_random_fact(self) -> tuple[CatFact, bool]:
        now = time.monotonic()
        if self._stored is not None:
            fact, expires_at = self._stored
            if now < expires_at:
                return fact, False

        try:
            fact, _ = await self._client.get_random_fact()
        except CatFactUnavailable:
            if self._stale_on_failure and self._last_known is not None:
                return self._last_known, True
            raise

        self._stored = (fact, now + self._ttl)
        self._last_known = fact
        return fact, False
