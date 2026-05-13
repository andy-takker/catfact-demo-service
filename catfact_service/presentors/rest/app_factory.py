from dishka import make_async_container
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI

from catfact_service.adapters.catfact.config import CatFactConfig
from catfact_service.adapters.catfact.di import CatFactProvider
from catfact_service.config import Config
from catfact_service.domains.use_cases.queries.di import UseCaseProvider
from catfact_service.presentors.rest.routers.api.router import router as api_router


def create_app(
    config: Config, context_overrides: dict[type, object] | None = None
) -> FastAPI:
    app = FastAPI(
        title=config.app.title,
        description=config.app.description,
        version=config.app.version,
        debug=config.app.debug,
    )
    app.include_router(api_router)
    container_context: dict[type, object] = {
        CatFactConfig: config.catfact,
    }
    if context_overrides:
        container_context.update(context_overrides)
    container = make_async_container(
        CatFactProvider(),
        UseCaseProvider(),
        context=container_context,
    )
    setup_dishka(container=container, app=app)
    return app
