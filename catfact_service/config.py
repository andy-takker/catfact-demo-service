from dataclasses import dataclass, field
from os import environ

from catfact_service.adapters.catfact.config import CatFactConfig


@dataclass(frozen=True, kw_only=True, slots=True)
class AppConfig:
    title: str = field(default_factory=lambda: environ.get("APP_TITLE", "catfact"))
    description: str = field(
        default_factory=lambda: environ.get("APP_DESCRIPTION", "Catfact API")
    )
    version: str = field(default_factory=lambda: environ.get("APP_VERSION", "1.0.0"))
    debug: bool = field(
        default_factory=lambda: environ.get("APP_DEBUG", "False").lower() == "true"
    )


@dataclass(frozen=True, kw_only=True, slots=True)
class HttpConfig:
    host: str = field(default_factory=lambda: environ.get("APP_HTTP_HOST", "0.0.0.0"))
    port: int = field(default_factory=lambda: int(environ.get("APP_HTTP_PORT", 8080)))


@dataclass(frozen=True, slots=True, kw_only=True)
class Config:
    app: AppConfig = field(default_factory=AppConfig)
    http: HttpConfig = field(default_factory=HttpConfig)
    catfact: CatFactConfig = field(default_factory=CatFactConfig)
