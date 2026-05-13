from dishka import Provider, Scope, provide

from catfact_service.domains.interfaces.clients.catfact import ICatFactClient
from catfact_service.domains.use_cases.queries.get_daily_fact import (
    GetDailyFactUseCase,
)


class UseCaseProvider(Provider):
    scope = Scope.APP

    @provide
    def get_daily_fact(self, client: ICatFactClient) -> GetDailyFactUseCase:
        return GetDailyFactUseCase(client=client)
