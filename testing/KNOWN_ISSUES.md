# Known issues

## Defects

### Confirmed

- BUG-1: nginx `location /auth/token` is `limit_req zone=auth` at `5r/m` burst 3, keyed by `$http_authorization`. Ten logins within a few seconds, with no `Authorization` header, all return 200. An empty zone key is not accounted, so the documented limit does not apply.
- BUG-2: task-service `TaskCreate.title` was an unconstrained string. `POST /tasks` stored an empty title and a 10000-character title and returned 201.
  - Fixed. `TaskCreate.title` is `Field(min_length=1, max_length=255)`. Limit 255 chosen by the owner; DB column stays unbounded.
- BUG-3: task-service commits in the repository, then calls `publish_event`. A Kafka failure returns 500, the task row remains (a create stays stored, a start stays `in_progress`), the event is not published, and `cache_delete` does not run. `xfail(strict=True)` on create and start.
- BUG-4a: auth-service login wrote `user:{username}` (TTL 300 s) before it checked the password.
  - Fixed. The cache write runs only after the password check succeeds. A wrong password leaves no key. The payload is still `username`, `hashed_password`, and `role`, and a second login still reads that row.
- BUG-4b: the `user:{username}` entry stores `hashed_password`. `xfail(strict=True)` expects that entry to omit the hash.
  - Deferred. The proper fix caches only `username` and `role` and verifies against the DB hash, which changes the cache's purpose.
- BUG-5: webhook-receiver `receive_inbound` logged `event=<payload event>` after a successful publish, and the failure log did the same. structlog already takes that name as the message, so the call raised `TypeError` and the route returned 500 instead of 200. The Kafka message was published before the success log.
  - Fixed. Renamed the log kwarg to `event_name` on the success and failure logs, so `POST /webhooks/inbound` returns 200.
- BUG-6: api-gateway OpenAPI reused operationIds across methods (`proxy_auth_auth__path__post`, and the same pattern on `/tasks`, `/tasks/{path}`, and `/webhooks/{path}`). Which method name won changed between processes. `openapi-spec-validator` rejected the document. `GET /openapi.json` was still 200.
  - Fixed. Each proxy method is its own route with an explicit operationId, so the document validates. The snapshot keeps those operationIds.
- BUG-7: webhook-dispatcher sets `Idempotency-Key` to `str(payload.id)`. `task_created` and both `task_updated` deliveries for one task share that key.
- BUG-8: external-service-simulator `trigger_event` logged `event=body.event`. structlog already uses that name, so the call raised `TypeError` and `POST /trigger-event` returned 500 instead of 202. The background POST was scheduled before the log.
  - Fixed. Renamed the log kwarg to `event_name`, so `POST /trigger-event` returns 202.
- BUG-9: auth-service login queried `users.username`. A NUL byte is invalid UTF-8 (`0x00`), asyncpg raised, and `POST /auth/token` returned 500.
  - Fixed. Login rejects a NUL byte in the username with 422 before the query. Schemathesis no longer discards NUL.
- BUG-10: **opentelemetry.instrumentation.instrumentor** **error** ++Oct 8, 6:56:40.346 AM UTC++ SQLAlchemyInstrumentor only instruments "sqlalchemy >= 1.0.0, < 2.1.0", but currently installed version ("sqlalchemy 2.1.3") falls outside of that range, so nothing can be instrumented. During refactoring (R0) along with lockfile: to lock `sqlalchemy>=2.0,<2.1` in services and `saas_shared`, or update`opentelemetry-instrumentation-sqlalchemy`, to the version with `sqlalchemy 2.1`support.
  - Fixed. Pinned `sqlalchemy>=2.0,<2.1` so SQLAlchemyInstrumentor (supports `<2.1`) can instrument it; 2.1.3 was installed.
- BUG-12: scheduler-worker `retry_single_webhook` treats any `httpx.HTTPStatusError` as final (`autoretry_for` is only `httpx.RequestError`). A 4xx and a 5xx are each one POST. `xfail(strict=True)` expects a 5xx to be retried like `httpx.RequestError` (`max_retries` 5).
- BUG-13: task-service `POST /tasks` inserted `TaskCreate.title`. A NUL byte is invalid in a Postgres text column (`0x00`), asyncpg raised, and the route returned 500. A lone surrogate (`\ud800`) also returned 500: validation failed, then the 422 body could not be encoded.
  - Fixed. `TaskCreate.title` rejects a NUL byte and a lone surrogate with 422 before insert.
- BUG-14: external-service-simulator `trigger_event` discarded the `asyncio.create_task` result. The event loop keeps only a weak reference, so the inbound POST could be garbage-collected before it ran. `POST /trigger-event` still returned 202.
  - Fixed. The task is stored in `_background_tasks` until it finishes. The owner asked for this fix during S2 ruff cleanup.



### Candidates to confirm

Confirm in the layer that can observe the behaviour, then assign a BUG-n and `xfail(strict=True)`.

- The scheduler DLQ consumer sets `enable_auto_commit=True`, and `process_dlq` commits by consuming and closing before `retry_single_webhook` performs the HTTP call, so a rejected replay is not returned to `webhook_dlq`. The component tests call the Celery task directly and do not run the drain.
- Dispatcher `_produce` logs `kafka_produce_failed` and does not re-raise. Notification-worker catches `aiosmtplib.SMTPException` and `OSError`, counts them, and does not re-raise.
- The `role` claim is written at login and copied by gateway `verify_token` and `/auth/me`. No route checks it. There is no authZ.
- `GET /tasks` returns every row (`list_all`; no limit or offset). There is ONLY Clietn-side pagination and no backend pagination.



## Testability changes

- `infra/docker-compose.datadog.yml`, service `requirements.txt`, `saas_shared.logging`, `saas_shared.sentry_setup`, `saas_shared.telemetry`: removed Datadog (`ddtrace-run`, the `ddtrace` requirement, the log processor, and the Sentry hooks) so a missing package does not stamp `dd_trace_error` on every log line.
- Service and worker `Settings`, plus `migrations/alembic/env.py`: database host, Redis URL (including DB index), Kafka bootstrap, `WEBHOOK_URL`, JWT secret, SMTP host, gateway service URLs, and the simulator webhook URL are required environment variables. A missing variable fails settings load instead of falling back to a Docker DNS name. Lab `.env` files already set the previous values, so compose behaviour is unchanged. `OTLP_ENDPOINT` still defaults to the collector; tests clear it.
- `webhook-dispatcher` `WEBHOOK_BACKOFF_BASE` (default 1.0) and scheduler `DLQ_REPLAY_INTERVAL_SECONDS` (60) / `CLEANUP_INTERVAL_SECONDS` (300). `MAX_RETRIES` and `CLEANUP_COMPLETED_TASKS_MINUTES` (default 5) were already environment settings. Jitter stays 0..10% of the computed backoff.
- Compose healthchecks for mailhog, postgres-exporter, kafka-exporter, and the frontend. FastAPI `/health` checks were already present. `infra/test-stack.services` lists the test stack. `frontend/Dockerfile` `preview` stage runs `vite build` then `vite preview`; the default stage stays `dev`. `infra/docker-compose.test.yml` selects `preview`.
- `frontend/src/pages/LoginPage.tsx`: the login error `div` has `role="alert"` so `LoginPage` can use `get_by_role("alert")`. The message and the class are unchanged.
- `frontend/Dockerfile` preview `VITE_API_URL` build-arg (default `http://localhost`) and api-gateway `CORS_ORIGINS` (default empty, lab origins unchanged). The test stack publishes the UI on 5174 and nginx on 9080, so the bundle and the browser origin are not the lab's.
- BUG-11: `frontend/src/index.css` `.task-card__title` (`overflow-wrap: anywhere`) and `.column` (`min-width: 0`). A title with no spaces is one long word, so the board grid grows past the viewport and the target column leaves the screen. Wrapping keeps the word inside the column.
- task-service: `@app.on_event` startup and shutdown are one lifespan (`AsyncExitStack`: `engine.dispose` is registered first and runs last; `start_kafka` then `stop_kafka`; `start_redis` then `stop_redis`). Routes take `TaskServiceDep` (`DbSession` inside it). `POST /tasks` still returns 201.
- api-gateway: the shared `httpx.AsyncClient` is created in the lifespan (`timeout=gateway_timeout`), stored on `app.state.http_client`, and closed on shutdown. Proxy routes take `HttpClient` (`get_http_client`). The module-level client is gone. HTTP responses use `status.HTTP_*`.
- auth-service: `@app.on_event` startup and shutdown are one lifespan (`AsyncExitStack`: `engine.dispose` is registered first and runs last; `start_redis` then `stop_redis`). Routes take `AuthServiceDep` (`DbSession` inside it). `POST /auth/token` still returns 200. HTTP errors use `status.HTTP_401_UNAUTHORIZED`.
- webhook-receiver: `@app.on_event` startup and shutdown are one lifespan (`AsyncExitStack`: `start_kafka_producer` then `stop_kafka_producer`). `POST /webhooks/inbound` still returns 200 (`status.HTTP_200_OK`).
- external-service-simulator: HTTP responses use `status.HTTP_*`. `POST /trigger-event` still returns 202. A simulated failure still returns 500. The query parameter stays `status`.



## Decisions since the plan

- P0.1 item 4 skipped: the only import-time side effect the recon found is OpenTelemetry, and tests neutralise it with `OTLP_ENDPOINT=""` and `SENTRY_DSN=""` (no production change). Kafka and Redis already connect in startup.
- Toxiproxy has no in-image shell or HTTP client, so it has no compose healthcheck. Workers stay without one; the test kit checks the metrics port.
- P0.2: each service dependency group also installs `saas-shared[services]` from `../shared`. Image Dockerfiles install that extra and the service `requirements.txt` files do not; in-process imports need it.
- P0.2: `testcontainers` 4.15 has no `postgres` or `kafka` extras (those containers are in the core wheel). The dependency is `testcontainers[redis]`. Service groups use `redis` rather than `redis[asyncio]` because redis 8.1 publishes no `asyncio` extra.
- P0.2: ruff excludes `testing/docs`. Those notes embed Python samples that are not kit code.
- P1: worker database names replace hyphens with underscores (`test_task_service_component_gw0`). The skeleton interpolated the raw service name, which is not the name the definition of done checks for.
- P1: `needs_infra` is true only when `--service` is set or `INFRA=on`, and never for `integration`, `e2e_ui`, `smoke`, or `synthetic`. The skeleton's unit-path and `-m unit` heuristics are not used.
- P1: the template is migrated in `app_template_<head>_building` and renamed into place, so `CREATE DATABASE ... TEMPLATE` does not see an open connection to the source.
- P1: `UserRowFactory` sets `hashed_password` (the `users` column). The skeleton's `password_hash` is not a column. One argon2 hash of `user123` is computed at import.
- P1: pyright `extraPaths` includes `../shared`, and `saas-shared` is a base kit dependency, because row factories import `saas_shared.models`. A service group is no longer required for that import.
- P1: `service_env` sets `SERVICE_NAME` from the selected service. task-service `Settings` requires it and has no default.
- P1: `fastapi` is a base kit dependency. The task-service component conftest imports it, and the lint job runs `uv sync` without a service group.
- P2.6: Redis DB index is the service block plus the worker index. task-service block 0 (databases 0-7) and auth-service block 8 (databases 8-15) do not share an index at `--maxprocesses=8`. An index above 15 raises. Other services stay on block 0; two blocks of 8 fill Redis.
- P2.6: each xdist worker has its own Kafka consumer group (`service-layer-worker-uuid`). `KafkaEventReader` uses `auto_offset_reset=earliest` and waits still keep only the test's own id. The controller pre-creates `task_created`, `task_updated`, `webhook_inbound`, and `webhook_dlq`. The adapter plan used `latest` and did not pre-create topics.
- P2.6: `service_env` applies the catalogue `env` map. Gateway and auth `JWT_SECRET` are `LAB_JWT_SECRET`, the `JwtFactory` default. Scheduler `CELERY_*` uses that worker's Redis URL (`{redis_url}`), not lab index 2.
- P2.6: `t-component-all` treats pytest exit 5 (nothing collected) as success. Services without a component suite must not fail the parallel run. `make t-component SERVICE=...` still fails on exit 5.
- P3.1: the task-service ASGI client sets `raise_app_exceptions=False`, so a failed Kafka publish is the HTTP 500 from the exception middleware.
- P3.1: the task lifecycle state machine runs Hypothesis on a worker thread and schedules each step on the session loop. `RuleBasedStateMachine` rules are synchronous, and the app clients belong to that loop.
- P3.2: the auth-service ASGI client sets `raise_app_exceptions=False`, so a failed login dependency is the HTTP 500 from the exception middleware.
- P3.2: the auth component sets `TOKEN_EXPIRE_MINUTES=45` before import. Issued-token `exp` is checked against that value.
- P3.3: the api-gateway ASGI client sets `raise_app_exceptions=False`, matching the task-service and auth-service component clients.
- P3.3: the header test pins the request respx sees. The proxy omits `host`, `sentry-trace`, `baggage`, `traceparent`, and `tracestate`. With `OTLP_ENDPOINT` empty, the httpx instrumentor puts the client's `baggage`, `traceparent`, and `tracestate` back; `sentry-trace` stays absent; `Host` is the upstream hostname.
- P3.4: the webhook-receiver ASGI client sets `raise_app_exceptions=False`, so a failed publish is the HTTP 500 from the exception middleware.
- P3.4.2: the external-service-simulator ASGI client sets `raise_app_exceptions=False`, matching the other component clients.
- P4.1: `Envelope` is `extra="forbid"`. cat-contract calls the v1 model strict. `KafkaEventReader` still builds it from the known fields, so a non-v1 message stays `event_type="unknown"`.
- P4.1: captured producer tests are collected only when `--service` is that producer. Schema and legacy tests stay in every `tests/contract` session.
- P4.2: `HttpTaskApi` sets `ApiResponse.document`, matching the other HTTP adapters, so a contract test can `model_validate` the raw body.
- P4.2: Schemathesis sends on the pytest session loop via `httpx`. `from_asgi` drives a second lifespan and another loop, which breaks the async engine. `SCHEMA_EXAMPLES` defaults to 40. `POST /webhooks/inbound` is included in `test_generated_calls_match_openapi`.
- P5: `ci-gate` sets `working-directory` to the workspace. The workflow default is `testing/`, and that job does not checkout, so the directory would be missing.
- P5: `setup-uv` sets `python-version` 3.14. The kit requires it, and setup-uv looks for `pyproject.toml` in the repo root, which has none.
- P5: `open_app_lifespan` enters the service lifespan once. Component and contract each have a session fixture, and one pytest process runs both; a second startup replaces the Kafka producer.
- P5: `worker_db` clones once per process, and `_seed_factories` seeds once. The contract conftest imports the component fixtures, so pytest registers them again. A second clone runs `pg_terminate_backend` (`connection is closed`). A second `seed_random` rewinds ids already inserted in that database.
- P6.1: host Postgres is `5433` and Redis is `6380`, because `compose.deps.yml` already binds `5432` and `6379`. `DATABASE_URL` overrides the seed URL. `WEBHOOK_BACKOFF_BASE=0.2`, `DLQ_REPLAY_INTERVAL_SECONDS=5`, `CLEANUP_INTERVAL_SECONDS=10`. `CLEANUP_COMPLETED_TASKS_MINUTES` stays at the default 5.
- P6.1: Postgres keeps `shared_preload_libraries=pg_stat_statements` so `infra/postgres/init.sql` still runs, and adds the ADR-18 flags. The data directory is `PGDATA=/tmp/pgdata` on tmpfs. Compose 2.19 appends volumes, so the base `postgres_data` mount cannot be removed. `test-stack.services` drops ZooKeeper and adds WireMock.
- P6.2: `make t-int` passes `--dist loadgroup` so the nginx `serial` group stays on one worker.
- P6.2: health through the gateway and the `/metrics` series stay in smoke. `arch-integration.md` lists them as T2.
- P6.2: `X-Forwarded-For`, `X-Forwarded-Proto`, and `Host` are not on the HTTP response, and Jaeger is not in the test stack. The edge test sends a foreign Host plus those headers and asserts `/health` is 200 and `X-Request-ID` is echoed.
- P6.3: S4 stays inside S1 (the shared `Idempotency-Key`). S5 is not in the integration catalogue, so there is no chaos scenario. S2a is not `slow`; only the DLQ replay (S2b) is.
- P6.3: webhook stubs match the task title. The title is known before create; `payload.id` is assigned on insert, and the dispatcher can POST before a stub on that id exists.
- P6.3: the test stack sets the simulator `INTEGRATION_SERVICE_WEBHOOK_URL` to `http://api-gateway:8000/webhooks/inbound`. The lab value `http://localhost/webhooks/inbound` is the simulator itself inside its container.
- P7: the controller starts the shared stack for `e2e_ui` as well as `integration`, so UI workers read the same `session.json`. Login and the signed-out board visit use `@pytest.mark.anonymous` (no `storage_state`).
- P7: board columns and task cards have no accessible name or `data-testid`. Locators use `.column` / `.column__title` and `.task-card`. The login form already has labels. The card id is the `title` attribute on `.task-card__id`.
- P8.1: the gateway keeps the prefix (`/auth/{path}` → auth `/auth/{path}`), so auth, task, and webhook `/health` are not on the edge. The parametrized health check is `/health` (gateway) and `/external/health` (simulator via nginx). Login and create/read cover auth and task. Webhook-receiver has no published health route.
- P8.2: a Grafana SM scripted check is one file and cannot import local modules. `testing/synthetic/k6/critical_path.js` copies login and the request id; it does not import `load-tests/lib/helpers.js`. Lab compose does not publish Postgres, so `seed_synthetic_user` inserts from the `auth-service` container when port 5433 refuses the connection.
- P9: the `0 2 * * *` cron moved from `ci.yml` to `nightly.yml`. `ci.yml` keeps `SCHEMA_EXAMPLES` at 40.
- P9: `smoke.yml` input `start_stack` builds on the smoke runner. A `workflow_call` job cannot see another job's Docker.
- P9: a pull request runs integration with `-m "not slow and not chaos"`. Nightly runs firefox/webkit, 500 Schemathesis examples, and `--count 5`.
- P9.1: smoke runs as a step inside `integration` (`smoke.yml` kept for post-deploy).
- P9.1: the single `build` job is the only cache writer.
- P9.1: `chaos` only in nightly, `slow` also on main.
- P9.1: `--randomly-seed=run_id` for sharded jobs.
- P9.1: `component-contract` now needs `security`.
- P9: compose `env_file` paths are gitignored, so CI copies each tracked `.env.example` (except `testing/`) to `.env` before `up`. Readiness is the compose helpers; `stack_up` rebuilds and returns early when `BASE_URL` is set.
- P9.1: `docker-compose.test.yml` clears every base `env_file` with `!reset []` and sets required variables in `environment`. `OTLP_ENDPOINT` and `SENTRY_DSN` come from one anchor, both empty. task-service and migrations use `admin` / `saas` because those examples leave the database fields blank. Postgres in the overlay uses the same credentials, and its healthcheck does not interpolate `${POSTGRES_USER}`.
- P9.1: every CI bake and compose invocation passes both `infra/docker-compose.yml` and `infra/docker-compose.test.yml`. Bake's working directory is `infra`, because bake resolves `env_file` from the process cwd and ignores `!reset`. The required check is `ci-gate` (`if: always()`; `success` or `skipped` pass; `failure` and `cancelled` fail). There is no `smoke` job on the gate.
- P9.1: built services in the test overlay set `image: saas-test-<service>:latest`. Bake loads that tag. Compose, run from `infra/`, looks up the same name. Test images are `saas-test-*` and never overwrite the lab's `infra-*`. Container names stay unprefixed.
- P9.1: test nginx gets `extra_hosts` for `otel-collector`. `nginx.conf` resolves that name at startup, and the test stack does not run the collector.
- P9-perf: CI writes stack-boot phase times to the job summary. `test-stack.services` does not start kafka-ui, exporters, or observability. Integration and ui-e2e bake with `cache-from: type=gha`.
- Nightly: Schemathesis no longer discards NUL (BUG-9 fixed: a NUL username is 422). Postgres still rejects `0x00` in other text columns.
- Nightly: the flaky pass and the duration refresh run integration and `e2e_ui` in separate pytest processes. Playwright's sync plugin leaves an event loop running, and a later async test raises `Runner.run() cannot be called from a running event loop`. The UI flaky pass uses `--reruns 1` so one missed board drag is reported and retried.
- Nightly: the report job sets `GH_REPO` and does not checkout. `gh issue` was failing with `not a git repository` because that job has no `.git`.
- Nightly: `browsers` pinned to ubuntu-24.04; Playwright cache key includes VERSION_ID, because WebKit needs the image's ICU (libicudata.so.74) and a cache from another image broke launch.
- P10: fixtures live in purpose-named plugins registered once via pytest_plugins; autouse lives in the layer conftests; guards removed because double registration is no longer possible.
- P9-isolate: the test stack project is `saas-test`. `container_name` is reset. The ports file is removed. Compose >= 2.24 is required so `!override` replaces lab host ports in `docker-compose.test.yml`: nginx `9080`, frontend `5174` (`UI_URL`), simulator `8002`, mailhog `8026`, toxiproxy `8475`. Postgres `5434`, Redis `6381`, Kafka `9095`, gateway `8010`, and worker metrics `9111`–`9113` stay off the ports the current `infra` project already publishes. `compose.py` refuses to start when `COMPOSE_PROJECT_NAME` is set to anything else, and when Compose is older than 2.24. The synthetic probe and `testing/synthetic/compose.probe.yml` still target the dev lab (`infra_default`).
- P10-session-stale: `testing/.stack/session.json` outlived `down -v`. Tmpfs Postgres was empty, but an unexpired JWT skipped seed and login, so UI and `POST /auth/token` as admin returned 401. Reuse now requires the compose project, the postgres container id, and a live admin login.
- BUG-13: migration 0002 `tasks.title` is `sa.String()` with no length, so `max_length` stays 255 (BUG-2). A NUL byte and a lone surrogate in the title are 422.
- `infra/nginx/nginx.conf`: api zone is `$limit_key` at 20r/s (Authorization, or `$binary_remote_addr` when the header is empty). `limit_req_log_level warn`. Auth zone stays `$http_authorization` (BUG-1).
- CI: `stack` is true when any of the eight services changed, as well as `frontend/**` or the broad paths. A one-service pull request runs `build`, `integration` (`-m "not slow and not chaos"`), and `ui-e2e` (`-m critical`). `docs/**` alone still skips them. `ci-gate` still accepts `skipped`.
- CI cache: a shared GHA scope (`*.cache-from=type=gha`, `*.cache-to=type=gha,mode=max`) let each bake target overwrite the others. `build` in `ci.yml` and `nightly.yml` now writes `scope=<target>`; test-stack reads those scopes and does not write.
- CI coverage: measured total with shared and branch coverage is 81%. `component-contract` also passes `--cov=../shared/saas_shared`. `[tool.coverage.paths]` maps each runner tree to `/app`, and `../shared/saas_shared` to `/app/shared/saas_shared` and `/shared/saas_shared`. Every service image uses `/app`, so a container file that exists in more than one image maps to the first tree that has it. CI records the runner paths, which combine does not rewrite. `tests/` and `migrations/` are omitted. A push to `main` uses `--fail-under=80` as a drift guard; the plan is to ratchet that to 85 as shared gets covered. A pull request runs diff-cover at 85% on changed lines (`origin/<base>`); the combined report is partial because of the path filter, and a diff with no Python lines passes. No per-service thresholds: shared lines make those percentages noisy. `coverage` stays on `ci-gate`; `skipped` still passes.
- Security: Trivy config in the `security` job is report-only (`--exit-code 0`, Trivy v0.70.0). All ten Dockerfiles are DS-0002 HIGH (no non-root USER) and DS-0026 LOW (no HEALTHCHECK). Those need image changes and are not ignored. `.github/workflows` is scanned; Trivy 0.70 has no GitHub Actions misconfig scanner, so that path reports no supported files.
- Security: CodeQL is `.github/workflows/codeql.yml` (python, javascript-typescript, `build-mode: none`, weekly `0 6 * * 1`). It is outside `ci-gate`. Branch protection still requires `ci-gate` only until `codeql / python` and `codeql / javascript-typescript` are added by hand.
- Security: DAST, image signing, and SBOM attestations are omitted. This is a lab project with no production deployment yet.
- Security: Dependabot github-actions uses directory `/` (`.github/workflows` and a root `action.yml`). `.github/actions/setup-playwright` and `.github/actions/test-stack` are outside that search. Service `requirements.lock` files are not a Dependabot ecosystem. A uv update does not run `make lock`; lint fails until the eight `requirements.lock` files are exported and committed.
- Security: `npm audit --audit-level=high` failed on nanoid (GHSA-2v37-7h3g-55p8), source-map-js (GHSA-68fv-2mgg-jv7q), and vite `<=6.4.3`. `npm audit fix` clears the first two. `vite` is `^6.4.6` (`@vitejs/plugin-react` 4 allows vite 6). Moderates remain, including react-router.
- Dependabot groups `github/codeql-action/*` for every update type, so init and analyze move together. npm groups `@opentelemetry/*` the same way. Ignored: sqlalchemy minor and major (`shared` stays `>=2.0,<2.1`, BUG-10); OpenTelemetry `>=0.300`, `@opentelemetry/api` `>=1.10`, and `@opentelemetry/resources`, `sdk-trace-base`, and `sdk-trace-web` `>=3` (those need api 1.10, and sdk-trace 2.x needs api `<1.10`).



## Refactor decisions

- Deferred, not today: full R0 (pyproject per service, uv workspace, src/), layered api/application/domain/infrastructure, async scheduler-worker, service unit tests, engine-in-lifespan for services other than task/auth, thin-router case study.
- BUG-1 deferred: fixing the nginx zone key puts every test, smoke, UI login, synthetic user and k6 script behind one 5r/m bucket; needs test-stack and load-test rework.
- BUG-3 deferred: correct fix is a transactional outbox. BUG-7 deferred: idempotency key choice is a product decision.
- BUG-4b deferred: the cache stores `hashed_password` so a second login can verify without Postgres. Caching only `username` and `role` and verifying against the DB hash changes that purpose.
- P3.5/P3.6 are written now against current worker structure (not after a refactor); dispatcher tests use real Redpanda, only sleep/jitter/HTTP are patched.
- R-3.3: scheduler component calls `cleanup_old_tasks.apply` and `retry_single_webhook.apply`. The DLQ drain (`process_dlq`) stays untested, so the auto-commit candidate is not confirmed.

