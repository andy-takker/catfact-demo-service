# catfact-demo-service

[![test](https://github.com/andy-takker/catfact-demo-service/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/andy-takker/catfact-demo-service/actions/workflows/test.yml?query=branch%3Amain)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

A small FastAPI service that integrates with [catfact.ninja](https://catfact.ninja/) and demonstrates **five different ways** to test the integration — from the cheapest mock to the most realistic real-HTTP setup.

**Companion to the article (in Russian):** [«Почему ваши моки не ловят реальные баги?»](https://habr.com/ru/articles/1034864/). The code exactly as described in the article is tagged [`v1.0-article`](https://github.com/andy-takker/catfact-demo-service/tree/v1.0-article).

The most realistic level uses [`asyncly.srvmocker`](https://github.com/andy-takker/asyncly) — a real aiohttp test server in the same event loop. The anchor scenario "upstream returns 503, 503, 200 → the client retries, returns a fresh fact and caches it" is [`test_anchor__retry_503_503_200__returns_fresh_and_caches`](tests/presentors/rest/api/v1/catfact/test_level5_srvmocker.py).

## Why this repo exists

The hard part of HTTP integration testing isn't writing a mock — it's **picking the right level of realism for the bug class you actually care about**. This repo holds the same anchor scenario (`upstream returns 503, 503, 200 — we should retry and cache`) implemented as a test five different ways, side-by-side, so you can compare:

| File | Tool | Real HTTP? | What it can verify |
|------|------|-----------|--------------------|
| `tests/presentors/rest/api/v1/catfact/test_level1_di_override.py` | `dishka` context override | ❌ | Use-case + endpoint logic, stale fallback |
| `tests/presentors/rest/api/v1/catfact/test_level2_aioresponses.py` | `aioresponses` | ❌ | URL/method/payload, retry counts |
| `tests/presentors/rest/api/v1/catfact/test_level3_vcrpy.py` | `vcrpy` | ✅ (on record) | Golden snapshots of real responses |
| `tests/presentors/rest/api/v1/catfact/test_level4_httpserver.py` | `pytest-httpserver` | ✅ | Real timeouts, real sockets (Werkzeug in a thread) |
| `tests/presentors/rest/api/v1/catfact/test_level5_srvmocker.py` | `asyncly.srvmocker` | ✅ | Real aiohttp in the same event loop |
| `tests/presentors/rest/api/v1/catfact/test_appendix_unittest_mock.py` | `unittest.mock` | ❌ | Degenerate fallback to L1 when DI isn't available |

Layer-level unit tests (adapter, use-case) live under `tests/adapters/` and `tests/domains/`.

## What the service does

`GET /api/v1/catfact/daily-fact` returns one cat fact. Behavior:

- 24h in-memory TTL cache for the most recent successful fact.
- On cache miss: calls `https://catfact.ninja/fact` via `CatFactClient`.
- `CatFactClient` retries up to 3 times on 5xx / network errors / timeouts, with exponential backoff (`wait_exponential(multiplier=0.2, max=3)` via `tenacity`).
- If all retries fail and a stale cached value exists: return it with `"stale": true`.
- If nothing cached: return 503.

## Quick start

Prereqs: **Python 3.13+** and [`uv`](https://github.com/astral-sh/uv).

```bash
# create venv, install deps + dev tools, install pre-commit hooks
make develop

# run the service on http://0.0.0.0:8080
.venv/bin/python -m catfact_service

# hit the endpoint
curl http://localhost:8080/api/v1/catfact/daily-fact
```

To remove the venv: `make clean_dev`.

## Running tests

```bash
.venv/bin/pytest -q                                            # all 22 tests
.venv/bin/pytest tests/presentors/rest/api/v1/catfact/ -v      # only the five ladder tests
make test-ci                                                   # pytest + coverage + junit report (CI mode)
```

## Linting

```bash
make ruff          # style
make mypy          # types
make lint-ci       # all of the above (used in CI)
```

`make develop` also installs `pre-commit` hooks that run on each commit.

## Configuration

All config is read from environment variables (see `catfact_service/config.py`):

| Var | Default | Meaning |
|-----|---------|---------|
| `APP_TITLE` | `catfact` | FastAPI app title |
| `APP_DESCRIPTION` | `Catfact API` | FastAPI app description |
| `APP_VERSION` | `1.0.0` | FastAPI app version |
| `APP_DEBUG` | `False` | FastAPI debug mode |
| `APP_HTTP_HOST` | `0.0.0.0` | Uvicorn bind host |
| `APP_HTTP_PORT` | `8080` | Uvicorn bind port |
| `APP_CATFACT_URL` | `https://catfact.ninja` | Upstream base URL |
| `APP_CATFACT_TIMEOUT` | `1.0` | per-request timeout (sec) |
| `APP_CATFACT_RETRY_ATTEMPTS` | `3` | max retries |
| `APP_CATFACT_BACKOFF_MULT` | `0.2` | `wait_exponential` multiplier |
| `APP_CATFACT_BACKOFF_MAX` | `3.0` | `wait_exponential` max sleep (sec) |

## Architecture

Clean architecture inspired by [`andy-takker/example-web-service`](https://github.com/andy-takker/example-web-service):

```
catfact_service/
├── __main__.py           # uvicorn entry, `python -m catfact_service`
├── config.py             # top-level Config: AppConfig + HttpConfig + CatFactConfig
├── adapters/catfact/     # CatFactClient (aiohttp + tenacity), CachedCatFactClient,
│                         # dishka provider, msgspec response schema
├── application/          # cross-cutting (CatFactUnavailable)
├── domains/              # entities (CatFact), interfaces (ICatFactClient),
│                         # use case (GetDailyFactUseCase)
└── presentors/rest/      # FastAPI app, dishka integration, routers, schemas
```

Tests mirror the source tree:

```
tests/
├── conftest.py                              # registers pytest plugins
├── plugins/instances/                       # reusable fixtures (rest client, srvmocker, config)
├── adapters/catfact/                        # unit tests for the adapter
├── domains/use_cases/queries/               # unit tests for the use case
└── presentors/rest/api/v1/catfact/          # five ladder tests + appendix
```

Read the article for the full walkthrough.

## License

[MIT](./LICENSE)
