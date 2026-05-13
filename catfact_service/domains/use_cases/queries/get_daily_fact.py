from dataclasses import dataclass

from catfact_service.domains.entities.catfact import CatFact
from catfact_service.domains.interfaces.clients.catfact import ICatFactClient


@dataclass(frozen=True, slots=True, kw_only=True)
class DailyFactResult:
    fact: CatFact
    stale: bool


class GetDailyFactUseCase:
    def __init__(self, client: ICatFactClient):
        self._client = client

    async def execute(self) -> DailyFactResult:
        fact, is_stale = await self._client.get_random_fact()
        return DailyFactResult(fact=fact, stale=is_stale)
