from dataclasses import dataclass

import pytest

from catfact_service.application.exceptions import CatFactUnavailable
from catfact_service.domains.entities.catfact import CatFact
from catfact_service.domains.use_cases.queries.get_daily_fact import (
    DailyFactResult,
    GetDailyFactUseCase,
)


@dataclass
class _FakeClient:
    return_value: tuple[CatFact, bool] | None = None
    raise_exc: Exception | None = None
    call_count: int = 0

    async def get_random_fact(self) -> tuple[CatFact, bool]:
        self.call_count += 1
        if self.raise_exc is not None:
            raise self.raise_exc
        assert self.return_value is not None
        return self.return_value


async def test_use_case__returns_fresh_result_from_client():
    client = _FakeClient(return_value=(CatFact(fact="hello", length=5), False))
    use_case = GetDailyFactUseCase(client=client)

    result = await use_case.execute()

    assert result == DailyFactResult(fact=CatFact(fact="hello", length=5), stale=False)
    assert client.call_count == 1


async def test_use_case__marks_stale_when_client_returns_is_stale_true():
    client = _FakeClient(return_value=(CatFact(fact="hello", length=5), True))
    use_case = GetDailyFactUseCase(client=client)

    result = await use_case.execute()

    assert result == DailyFactResult(fact=CatFact(fact="hello", length=5), stale=True)


async def test_use_case__propagates_unavailable_when_client_fails():
    client = _FakeClient(raise_exc=CatFactUnavailable())
    use_case = GetDailyFactUseCase(client=client)

    with pytest.raises(CatFactUnavailable):
        await use_case.execute()
