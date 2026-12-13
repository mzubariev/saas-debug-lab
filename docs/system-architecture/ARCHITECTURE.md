# Architecture

SaaS Debug Lab is a small task-board backend built to be broken and debugged. It is deliberately a realistic microservice system: HTTP in front, Kafka behind, a few workers, and a full observability stack around it. This document explains how the pieces fit together and why they are shaped the way they are.

For ports, `depends_on` and the exact topic list, see [SERVICE_MAP.md](./SERVICE_MAP.md). For known defects, see [testing/KNOWN_ISSUES.md](../../testing/KNOWN_ISSUES.md).

## The big picture

The system has two halves. The **synchronous half** answers the user: nginx, the API gateway, and three small FastAPI services. The **asynchronous half** does everything that does not need to block the user: it reads events from Kafka and sends emails, calls webhooks, and cleans up old data.

```mermaid
flowchart LR
  client[Client / Frontend]
  nginx[nginx]
  gw[api-gateway]
  auth[auth-service]
  task[task-service]
  recv[webhook-receiver]
  pg[(Postgres)]
  redis[(Redis)]
  kafka[[Kafka]]
  notif[notification-worker]
  disp[webhook-dispatcher]
  sched[scheduler-worker]
  ext[External system]
 
  client --> nginx --> gw
  gw --> auth
  gw --> task
  gw --> recv
  auth --> pg
  auth --> redis
  task --> pg
  task --> redis
  task -- task events --> kafka
  recv -- inbound events --> kafka
  kafka --> notif
  kafka --> disp
  disp -- HTTP webhook --> ext
  disp -- failures --> kafka
  kafka -- failed webhooks --> sched
  sched -- retry --> ext
  sched -- cleanup --> pg
```

## The request path

Every request enters through **nginx**, which is the only thing exposed to the outside. It rate-limits traffic and forwards everything to the **api-gateway**.

The gateway is a thin proxy with one important job: it checks the JWT on `/tasks` routes. It verifies the signature itself using the shared secret and never calls the auth-service to do so. That keeps authentication off the hot path: a request for a task costs one local signature check, not an extra network hop. The trade-off is that a token stays valid until it expires (30 minutes), because nobody can revoke it centrally.

Behind the gateway:

- **auth-service** checks the username and password (argon2 hashes in Postgres) and issues the JWT. It keeps a short-lived copy of the user in Redis.
- **task-service** owns tasks: create, list, and move a task through `created → in_progress → completed`. It reads through a Redis cache (lists for 60 s, single tasks for 120 s) and invalidates it on every change.
- **webhook-receiver** accepts events from outside systems and puts them on Kafka.
Postgres is a single database shared by auth and task. The schema is managed by one Alembic migration history, run by a one-shot `migrations` container before the services start.

## What happens when a task is created

This is the main flow in the system, and the best way to see how both halves connect.

1. The client calls `POST /tasks`. The gateway validates the token and forwards the call.
2. task-service writes the task to Postgres.
3. Right after the commit, it publishes a `task.created` event to Kafka and clears the list cache.
4. The user gets `201` immediately. Nothing below is on their critical path.
5. Two consumers, each with its own consumer group, receive the same event:
   - **notification-worker** sends an email (through Toxiproxy to MailHog in the lab).
   - **webhook-dispatcher** calls an external URL with the task.

Moving a task (`start`, `complete`) works the same way with a `task.updated` event, which only the dispatcher consumes.  

## Reliable webhook delivery

The webhook-dispatcher is where most of the failure handling lives, which is why the lab leans on it for incident exercises.

- It tries each delivery up to **3 times**, waiting about 1 s and then 2 s between attempts (exponential backoff with a little random jitter).
- A **4xx** response is treated as the receiver's final word and is not retried.
- A delivery that still fails goes to a **dead-letter queue** (the `webhook_dlq` Kafka topic).
- The **scheduler-worker** (Celery) drains that queue every 60 seconds and retries each message once more, with its own retry rules for network errors.
The scheduler-worker has a second, unrelated job: every 5 minutes it deletes tasks that were completed more than 5 minutes ago, so the board does not grow forever during load tests.

The **external-service-simulator** plays the role of the outside world. You can make it fail, slow down, or return odd status codes, which gives the dispatcher something realistic to struggle with.

## Events on Kafka

Kafka runs as a single broker in KRaft mode. All messages use one small envelope: `event_type`, `version`, `trace_id`, `timestamp` and a `payload`. Having one envelope means every consumer parses messages the same way, and the `trace_id` lets a single user action be followed from the HTTP request, through Kafka, into the worker that handled it.

Four topics matter: `task_created`, `task_updated`, `webhook_inbound` and `webhook_dlq`. (`webhook_inbound` is published but nothing consumes it yet).  

## Observability

Observability is a first-class part of the project, not an add-on. It runs under a separate Compose profile so the core system can start without it.

| You want to see | Tool | How it gets there |
| --- | --- | --- |
| Logs | Kibana | Services write structured JSON to stdout; Fluent Bit ships it to Elasticsearch |
| Metrics | Grafana | Every service exposes `/metrics`; Prometheus scrapes it; plus Kafka and Postgres exporters |
| Traces | Jaeger | Services send OpenTelemetry spans through a collector |
| Errors | Sentry | Optional; enabled by setting a DSN |
| Alerts | Telegram | Grafana alert rules post to a Telegram chat |

The pieces are linked by `trace_id`. From an error log you can jump to the full trace in Jaeger, to the surrounding logs in Kibana, or to the issue in Sentry, and from a metric spike you can jump to an example trace. That linking is the point of the setup: practise going from a symptom to a cause.

## Key design decisions

**One shared code package.** Logging, metrics, tracing, health endpoints, the Kafka envelope and the database models live in `shared/saas_shared` and are installed into every service. Services stay small, and every service behaves the same way operationally.

**Kafka between services, HTTP only at the edge.** Anything that can happen later does. This keeps request latency low and lets the workers fail, restart, or fall behind without the user noticing, at the price of eventual consistency and the failure modes described above.

**Local JWT verification.** Chosen for speed and simplicity; the cost is no token revocation and, today, no authorisation yet: the `role` claim is issued but no route checks it.

**A separate test stack.** The automated tests run on their own Compose project (`saas-test`) with different ports and settings, so they never touch the lab you are experimenting with. See the [test kit](../../testing/README.md).

## Known limitations

These are deliberate or deferred, and each one is a good debugging exercise:

- **Publish after commit** can lose an event (see above). Fix: transactional outbox.
- **Webhook idempotency.** The dispatcher uses the task ID as the idempotency key, so the `created` and `updated` deliveries for one task share a key, and a receiver that deduplicates by key would drop the later ones. The scheduler's replay sends no key at all.
- **Replay treats server errors as final.** The scheduler retries network errors but treats any HTTP error status, including 5xx, as permanent.
- **Health checks are static.** `/health` and `/ready` always return 200 and do not check Postgres, Redis or Kafka, so Compose reports a service as healthy even when its dependencies are down.
- **No authorisation** by role.
- **Inbound webhooks** - no HMAC-signature in requests.
- **Login is not rate-limited.** The nginx limit on `/auth/token` is keyed by the `Authorization` header, which login requests do not carry, so the limit never applies.
- `GET /tasks` **is not paginated.** It returns every row; the frontend pages on its own.