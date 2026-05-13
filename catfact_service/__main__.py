import uvicorn

from catfact_service.config import Config
from catfact_service.presentors.rest.app_factory import create_app


def main() -> None:
    config = Config()
    app = create_app(config=config)

    uvicorn.run(
        app,
        host=config.http.host,
        port=config.http.port,
        forwarded_allow_ips="*",
        log_config=None,
        loop="uvloop",
    )


if __name__ == "__main__":
    main()
