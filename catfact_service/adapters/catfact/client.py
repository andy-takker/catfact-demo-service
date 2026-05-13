import asyncio
from http import HTTPStatus

import aiohttp
import msgspec
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from catfact_service.adapters.catfact.config import CatFactConfig
from catfact_service.adapters.catfact.schemas.fact import CatFactStruct
from catfact_service.application.exceptions import CatFactUnavailable
from catfact_service.domains.entities.catfact import CatFact


class _UpstreamError(Exception):
    """Internal — signals a retriable upstream failure."""


class CatFactClient:
    def __init__(self, config: CatFactConfig, session: aiohttp.ClientSession):
        self._config = config
        self._session = session
        self._get_random_fact_with_retry = retry(
            stop=stop_after_attempt(config.retry_attempts),
            wait=wait_exponential(
                multiplier=config.backoff_multiplier,
                max=config.backoff_max,
            ),
            retry=retry_if_exception_type(
                (aiohttp.ClientError, asyncio.TimeoutError, _UpstreamError)
            ),
            reraise=True,
        )(self._get_random_fact_once)
        self._timeout = aiohttp.ClientTimeout(total=self._config.timeout)

    async def get_random_fact(self) -> tuple[CatFact, bool]:
        try:
            fact = await self._get_random_fact_with_retry()
        except (TimeoutError, aiohttp.ClientError, _UpstreamError) as exc:
            raise CatFactUnavailable() from exc
        return fact, False

    async def _get_random_fact_once(self) -> CatFact:

        try:
            async with self._session.get(
                f"{self._config.url}/fact",
                timeout=self._timeout,
            ) as resp:
                if resp.status >= HTTPStatus.INTERNAL_SERVER_ERROR:
                    raise _UpstreamError(f"status={resp.status}")
                resp.raise_for_status()
                data = await resp.read()
        except aiohttp.ClientResponseError as exc:
            if exc.status >= HTTPStatus.INTERNAL_SERVER_ERROR:
                raise _UpstreamError(str(exc)) from exc
            raise
        struct = msgspec.json.decode(data, type=CatFactStruct)
        return CatFact(fact=struct.fact, length=struct.length)
