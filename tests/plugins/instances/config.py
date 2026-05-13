import pytest
from yarl import URL

from catfact_service.adapters.catfact.config import CatFactConfig
from catfact_service.config import AppConfig, Config


@pytest.fixture
def catfact_config(catfact_url: URL) -> CatFactConfig:
    return CatFactConfig(
        url=str(catfact_url),
        timeout=1.0,
        retry_attempts=3,
        backoff_multiplier=0.1,
        backoff_max=2.0,
    )


@pytest.fixture
def app_config() -> AppConfig:
    return AppConfig(
        title="Catfact", description="Catfact API", version="1.0.0", debug=True
    )


@pytest.fixture
def config(catfact_config: CatFactConfig) -> Config:
    return Config(
        catfact=catfact_config,
    )
