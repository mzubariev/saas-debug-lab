# SaaS Debug Lab

A distributed backend system built as a target for quality engineering work, together with the tooling around it: a layered test framework, CI quality gates, load and chaos experiments, and an observability stack for diagnosing failures. It is a personal project, not a product.

![Task board frontend](docs/images/project-dashboard-frontend.png)

## Scope

- **Test framework.** Unit, contract, component, integration and e2e browser tests. Component and integration tests run against real Postgres, Redis and Kafka instead of mocks. The same test flows run in-process or against a full Docker stack by swapping a single HTTP transport.
- **CI quality gates.** Path-based test selection on pull requests, dependency audit and secret scanning on every build, and a single required check (`ci-gate`) that controls merging. A nightly run adds extended fuzzing, cross-browser runs and repeated runs to detect flaky tests.
- **Post-deploy verification.** A smoke suite and a synthetic probe that run against a deployed environment.
- **Observability.** Logs, metrics, traces and errors are correlated through a single `trace_id`.
- **Non-functional testing.** k6 load scenarios and chaos experiments.

## System under test

A task-board backend. Users sign in, create tasks and move them between columns. Each task event is published to Kafka and consumed by workers that send email notifications and deliver webhooks to an external system, with retries and a dead-letter queue.

```mermaid
flowchart LR
  client[Client] --> nginx[nginx] --> gw[api-gateway]
  gw --> auth[auth-service]
  gw --> task[task-service]
  gw --> recv[webhook-receiver]
  auth --> db[(Postgres)]
  task --> db
  auth --> cache[(Redis)]
  task --> cache
  task --> kafka[[Kafka]]
  recv --> kafka
  kafka --> notif[notification-worker]
  kafka --> disp[webhook-dispatcher]
  kafka --> sched[scheduler-worker]
  disp --> ext[External system]
  sched --> db
```

The API responds as soon as a task is saved; notifications and webhooks are handled asynchronously through Kafka. The design, its trade-offs and its limitations are described in [ARCHITECTURE.md](docs/system-architecture/ARCHITECTURE.md).

## Testing

### Pre-merge checks

About 210 automated tests across five layers, written with pytest and Playwright. They run on every pull request and decide whether a change can be merged.

| Layer | What it checks |
| --- | --- |
| Unit | The test kit's own helpers |
| Contract | API schemas (OpenAPI snapshots, Schemathesis fuzzing) and Kafka event formats |
| Component | A single service with a real database, cache and Kafka |
| Integration | Behaviour across services: events, email, webhooks, the nginx edge |
| E2E UI | The frontend in a real browser |

Design decisions:

- **Isolation.** Each test worker gets its own database, cloned from a migrated template, so tests run in parallel without sharing state.
- **Separate test stack.** Integration and browser tests run on a dedicated Compose project with its own ports, independent of the development environment.
- **Parity with shipped images.** CI and the service images use the same Python version and locked dependencies.
- **Traceable runs.** `make t-int-traced` adds a Jaeger sink, so a single test call can be followed across services.
- **Expected-failure tests.** A defect that the suite can observe is kept as an `xfail(strict=True)` test. When the defect is fixed the test starts passing, the strict marker fails the run, and the marker has to be removed.

Commands and details: [testing/README.md](testing/README.md).

### CI

|                                                                                                                   |                                                                                                   |
| ----------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| ![Pull request blocked by a failing gate](docs/images/ci-pr-blocked-to-merge.png) A failing gate blocks the merge | ![Pull request with all checks passed](docs/images/ci-pr-all-checks-passed.png) All checks passed |

### Post-deploy verification

These checks run against a deployed environment rather than as part of the merge gate.

- **Smoke tests** (7 tests). Edge health, login with a seeded user, task creation and retrieval, the metrics endpoint and frontend availability. The suite runs against any environment given by `SMOKE_BASE_URL`, through a dedicated workflow that can be called after a deployment. In CI it also runs once on the test stack before the integration tests.
- **Synthetic probe.** A k6 script walks the critical path: login, create, read, start and complete a task. Each step is checked for success rate and p(95) latency. It runs from the command line and as a Grafana Synthetic Monitoring scripted check.

![Synthetic monitoring of the critical path](docs/images/grafana-synthetic-monitoring-critical-path.png)

## Observability

- **Metrics:** Prometheus and Grafana, with alerts delivered to Telegram.
- **Logs:** structured JSON, shipped by Fluent Bit to Elasticsearch and viewed in Kibana.
- **Traces:** OpenTelemetry, viewed in Jaeger.
- **Errors:** Sentry (optional).
All four are correlated by `trace_id`. A metric exemplar links to a trace, a trace links to its logs, and a log entry links to Kibana, Jaeger and Sentry for the same identifier. The screenshots below follow that path from dashboard to alert.

|                                                                                                                                                     |                                                                                                                                                                                                      |
| --------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ![Grafana system health dashboard](docs/images/grafana-dashboard-system-health.png) Grafana: system health                                          | ![Grafana links from metrics and logs to traces](docs/images/grafana-interlinking.png) Grafana: jump from a metric or log to its trace                                                               |
| ![Grafana Explore with traces and logs side by side](docs/images/grafana-explore-traces-and-logs.png) Grafana Explore: logs and traces side by side | ![Jaeger trace across services](docs/images/jaeger-tracing.png) Jaeger: one request across services                                                                                                  |
| ![Jaeger error log inside a trace](docs/images/jaeger-error-log-in-trace.png) Jaeger: error log inside the trace                                    | ![Kibana error log with a link to Jaeger](docs/images/kibana-error-and-link-to-jaeger.png) Kibana: an error log linking back to its trace                                                            |
| ![Sentry issues filtered by trace id](docs/images/sentry-filter-by-otel-trace-id.png) Sentry: issues filtered by trace id                           | ![Sentry issue page](docs/images/sentry-issue-page.png) Sentry: issue page                                                                                                                           |
| ![Sentry issue with links to Grafana, Jaeger and Kibana](docs/images/sentry-interlinking.png) Sentry: links to Grafana, Jaeger and Kibana           | ![Alert firing in Telegram](docs/images/grafana-alerts-to-telegram-firing.png) ![Alert resolved in Telegram](docs/images/grafana-alert-to-telegram-resolved.png) Telegram: alert firing and resolved |

 Details: [observability.md](docs/system-architecture/observability.md).

## Load and chaos

**Load tests** (k6) cover a steady baseline, a traffic spike, sustained concurrency, a webhook retry storm and slow clients, for example `make load-spike`. A regular run enforces performance thresholds; with `CHAOS=1` the run only reports metrics. See [load-tests/README.md](load-tests/README.md).

**Chaos scenarios** combine a fault with load: pausing a Kafka consumer, stopping Kafka, exhausting the database connection pool, flushing the cache during a traffic spike, and others. Run one with `make chaos-scenario SCENARIO=kafka_lag`, or use `make chaos-random` to select one at random. Each scenario restores the environment on exit. See [chaos/README.md](chaos/README.md).

## Run it locally

Requires Docker with Compose 2.24 or newer.

1. Copy the env files from their `.example` versions.
2. Start the `core` profile, and optionally `observability`.
3. Seed demo users and tasks. Postgres is not published to the host, so the seed script runs inside its network.
4. Open <http://localhost:5173> and sign in as `admin` / `admin123`.

All commands, variables and ports are listed in the [setup guide](docs/system-architecture/setup.md).

## Documentation

| Topic | Where |
| --- | --- |
| Architecture and design decisions | [ARCHITECTURE.md](docs/system-architecture/ARCHITECTURE.md) |
| Ports, dependencies, data flows | [SERVICE_MAP.md](docs/system-architecture/SERVICE_MAP.md) |
| Setup and first run | [setup.md](docs/system-architecture/setup.md) |
| Observability | [observability.md](docs/system-architecture/observability.md) |
| Test framework | [testing/README.md](testing/README.md) |
| Load testing | [load-tests/README.md](load-tests/README.md) |
| Chaos engineering | [chaos/README.md](chaos/README.md) |

## Known issues

Open issues and limitations, recorded in [testing/KNOWN_ISSUES.md](testing/KNOWN_ISSUES.md). Each has a planned fix in the roadmap below.

| ID | Description |
| --- | --- |
| BUG-1 | The nginx rate limit on `/auth/token` is keyed by the `Authorization` header, which login requests do not carry, so the limit is never applied. |
| BUG-3 | task-service commits a task and then publishes the event. If Kafka is unavailable the request fails with 500, the task remains stored and the event is never published. |
| BUG-4b | The `user:{username}` Redis entry created at login contains the password hash and lives for 300 seconds. |
| BUG-7 | webhook-dispatcher uses the task ID as the `Idempotency-Key`, so the `task_created` and `task_updated` deliveries for one task share a key. |
| BUG-12 | On dead-letter replay, scheduler-worker retries network errors but treats any HTTP error status, including 5xx, as final. |
| — | No authorization: the `role` claim is issued and forwarded, but no route checks it. |
| — | `GET /tasks` returns every row; pagination is done in the browser. |

## Roadmap

**Quality**

- Fix the login rate limit (BUG-1), together with the test-stack and load-test changes it requires.

**System**

- Transactional outbox, so a Kafka failure cannot lose an event (BUG-3).
- Cache only `username` and `role` and verify passwords against the database hash (BUG-4b).
- Decide on the idempotency key for webhook deliveries (BUG-7).
- Retry 5xx responses on dead-letter replay (BUG-12).
- Server-side pagination for `GET /tasks`.
- `/ready` probe acts the same as `/health` - always returns 200 and do not check Postgres, Redis or Kafka, so Compose reports a service as healthy even when its dependencies are down.
- Hide /metrics endpoints at the Nginx level.
- Move JWT to cookies (HttpOnly) instead of localStorage
- Consider switching to Async scheduler-worker instead of sync Celery.
- Consider using opentelemetry-instrumentation-aiokafka and opentelemetry-instrumentation-kafka-python instead (if still use sync Celery) of custom implementations.
- Role-based authorization.
- Consider using cAdvisor / node_exporter instead of custom metrics for CPU & RAM utilization. Currently, machine_cpu_cores does not respect Docker limitations and shows all CPU logical cores of a host node

**Structure**

- One `pyproject` per service in a uv workspace.
- Refactor all the services and workers.