from collections.abc import AsyncIterator

import aiohttp
from dishka import Provider, Scope, provide

from catfact_service.adapters.catfact.cached import CachedCatFactClient
from catfact_service.adapters.catfact.client import CatFactClient
from catfact_service.adapters.catfact.config import CatFactConfig
from catfact_service.domains.interfaces.clients.catfact import ICatFactClient


class CatFactProvider(Provider):
    scope = Scope.APP

    @provide
    async def session(self) -> AsyncIterator[aiohttp.ClientSession]:
        async with aiohttp.ClientSession() as session:
            yield session

    @provide
    def raw_client(
        self, config: CatFactConfig, session: aiohttp.ClientSession
    ) -> CatFactClient:
        return CatFactClient(config=config, session=session)

    @provide
    def client(self, raw_client: CatFactClient) -> ICatFactClient:
        return CachedCatFactClient(client=raw_client, ttl=86400, stale_on_failure=True)
