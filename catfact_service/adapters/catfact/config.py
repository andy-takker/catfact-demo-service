import os
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True, kw_only=True)
class CatFactConfig:
    url: str = field(
        default_factory=lambda: os.environ.get(
            "APP_CATFACT_URL", "https://catfact.ninja"
        )
    )
    timeout: float = field(
        default_factory=lambda: float(os.environ.get("APP_CATFACT_TIMEOUT", "1.0"))
    )
    retry_attempts: int = field(
        default_factory=lambda: int(os.environ.get("APP_CATFACT_RETRY_ATTEMPTS", "3"))
    )
    backoff_multiplier: float = field(
        default_factory=lambda: float(os.environ.get("APP_CATFACT_BACKOFF_MULT", "0.2"))
    )
    backoff_max: float = field(
        default_factory=lambda: float(os.environ.get("APP_CATFACT_BACKOFF_MAX", "3.0"))
    )
