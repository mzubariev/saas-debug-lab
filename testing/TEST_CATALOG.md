# Test catalog

Local inventory. Paths are pytest paths under `testing/`. Layer markers (`unit`, `contract`, `component`, `integration`, `e2e_ui`, `smoke`, `synthetic`) come from the directory. The marker column is only `slow`, `chaos`, `critical`, `clean_db`, and `xfail(strict)` plus `BUG-n`.

Deps for component and contract: postgres, redis, redpanda. Compose stack for integration and UI: postgres, redis, kafka, migrations, auth-service, task-service, webhook-receiver, webhook-dispatcher, external-service-simulator, notification-worker, scheduler-worker, api-gateway, nginx, mailhog, wiremock, toxiproxy, frontend.

A pytest parameter id is one case. Component tests are one `--service` per session. Contract HTTP tests collect for each of the five HTTP services (`task-service`, `auth-service`, `api-gateway`, `webhook-receiver`, `external-service-simulator`); the three workers do not collect `tests/contract/http`. Hypothesis examples inside one test are one case.

## Totals


| Layer       | Cases       |
| ----------- | ----------- |
| unit        | 62          |
| component   | 104         |
| contract    | 35          |
| integration | 8           |
| e2e_ui      | 4           |
| smoke       | 7           |
| synthetic   | 1 k6 script |


Pytest cases: 220. Synthetic is not a pytest item.

Component cases by service:


| Service                    | Cases |
| -------------------------- | ----- |
| task-service               | 30    |
| auth-service               | 21    |
| api-gateway                | 19    |
| webhook-receiver           | 7     |
| external-service-simulator | 3     |
| webhook-dispatcher         | 11    |
| notification-worker        | 6     |
| scheduler-worker           | 7     |


Contract cases:


| Group                                             | Cases |
| ------------------------------------------------- | ----- |
| events, no `--service`                            | 10    |
| events, produced                                  | 3     |
| `test_openapi_document_is_valid` x 5 services     | 5     |
| `test_openapi_matches_snapshot` x 5 services      | 5     |
| `test_generated_calls_match_openapi` x 5 services | 5     |
| consumer and NUL login                            | 7     |


Two of the five Schemathesis cases skip (`api-gateway`, `external-service-simulator`).


| Marker        | Cases |
| ------------- | ----- |
| slow          | 1     |
| chaos         | 0     |
| critical      | 2     |
| clean_db      | 2     |
| xfail(strict) | 4     |


The unit, integration, and service-agnostic event dumps match these counts (62, 8, and 10). The e2e_ui dump footer says 7 collected and lists 4 `[chromium]` node ids. The smoke dump footer says `1 test` and lists 5 functions; the file is 7 cases. Component tests and contract HTTP tests were not in those dumps.

## xfail(strict)


| BUG    | Test                                                   | Service          | File                                            |
| ------ | ------------------------------------------------------ | ---------------- | ----------------------------------------------- |
| BUG-3  | `test_create_publish_failure_stores_nothing`           | task-service     | tests/component/task_service/test_tasks.py      |
| BUG-3  | `test_start_publish_failure_keeps_the_previous_status` | task-service     | tests/component/task_service/test_tasks.py      |
| BUG-4b | `test_user_cache_omits_the_password_hash`              | auth-service     | tests/component/auth_service/test_auth.py       |
| BUG-12 | `test_replay_retries_when_the_receiver_returns_5xx`    | scheduler-worker | tests/component/scheduler_worker/test_replay.py |




## Collected tests



### unit

Service is `saas_testkit`. No `slow`, `chaos`, `critical`, `clean_db`, or `xfail`.


| Layer | Service      | File                              | Test                                                                 | Markers | What it asserts                                                                                           |
| ----- | ------------ | --------------------------------- | -------------------------------------------------------------------- | ------- | --------------------------------------------------------------------------------------------------------- |
| unit  | saas_testkit | tests/unit/test_events.py         | `test_envelope_factory_builds_v1_payload` x 4 cases                  | —       | Built envelope is `v1`, `event_type` matches the case, and the payload validates as that model.           |
| unit  | saas_testkit | tests/unit/test_events.py         | `test_matches_task_id_accepts_string_payload_for_uuid`               | —       | `matches_task_id` accepts a payload `id` that is the UUID as a string.                                    |
| unit  | saas_testkit | tests/unit/test_polling.py        | `test_eventually_returns_first_non_none_value`                       | —       | `eventually` returns the first non-None value and stops on the third probe.                               |
| unit  | saas_testkit | tests/unit/test_polling.py        | `test_eventually_retries_assertion_errors`                           | —       | `eventually` retries an `AssertionError` and then returns the probe value.                                |
| unit  | saas_testkit | tests/unit/test_polling.py        | `test_eventually_awaits_async_probes`                                | —       | `eventually` awaits an async probe and returns its value.                                                 |
| unit  | saas_testkit | tests/unit/test_polling.py        | `test_eventually_propagates_unexpected_errors`                       | —       | A `RuntimeError` from the probe propagates.                                                               |
| unit  | saas_testkit | tests/unit/test_polling.py        | `test_eventually_timeout_reports_message_and_elapsed`                | —       | Timeout raises `PollTimeout` with the message, and the cause is the `AssertionError`.                     |
| unit  | saas_testkit | tests/unit/test_polling.py        | `test_eventually_rejects_negative_timeout`                           | —       | A negative timeout raises `ValueError`.                                                                   |
| unit  | saas_testkit | tests/unit/test_polling.py        | `test_eventually_accepts_false`                                      | —       | A probe that returns `False` is a finished result.                                                        |
| unit  | saas_testkit | tests/unit/test_context.py        | `test_traceparent_matches_w3c_shape`                                 | —       | `traceparent` matches the W3C shape, and headers carry `X-Request-ID` and `traceparent`.                  |
| unit  | saas_testkit | tests/unit/test_context.py        | `test_unique_title_is_short_and_omits_the_nodeid`                    | —       | `unique_title` is 25 characters, omits the node id, and `X-Request-ID` stays the full test id.            |
| unit  | saas_testkit | tests/unit/test_context.py        | `test_unique_title_changes_on_every_call`                            | —       | Two `unique_title` calls differ and share the run and test stem.                                          |
| unit  | saas_testkit | tests/unit/test_context.py        | `test_unique_title_without_context_raises`                           | —       | `unique_title` with no bound context raises `RuntimeError`.                                               |
| unit  | saas_testkit | tests/unit/test_context.py        | `test_current_context_without_binding_raises`                        | —       | `current_context` with no binding raises `RuntimeError`.                                                  |
| unit  | saas_testkit | tests/unit/test_template_db.py    | `test_building_name_is_the_final_name_plus_suffix`                   | —       | The building database name is the final name plus `_building`.                                            |
| unit  | saas_testkit | tests/unit/test_template_db.py    | `test_missing_template_is_built_then_renamed`                        | —       | A missing template is created under the building name, upgraded, then renamed to the final name.          |
| unit  | saas_testkit | tests/unit/test_template_db.py    | `test_existing_template_is_reused_after_the_leftover_is_dropped`     | —       | An existing template is reused, Alembic does not run, and only the leftover building database is dropped. |
| unit  | saas_testkit | tests/unit/test_template_db.py    | `test_failed_upgrade_drops_the_building_database`                    | —       | A failed upgrade raises, does not rename, and drops the building database twice.                          |
| unit  | saas_testkit | tests/unit/test_factories.py      | `test_task_create_build_with_context_uses_a_short_title`             | —       | `TaskCreateFactory.build()` yields a `TaskCreate` whose title matches the short `unique_title` pattern.   |
| unit  | saas_testkit | tests/unit/test_factories.py      | `test_task_row_build_with_context_uses_created_status`               | —       | `TaskRowFactory.build()` sets status `created`.                                                           |
| unit  | saas_testkit | tests/unit/test_factories.py      | `test_task_row_factory_leaves_relationships_unset`                   | —       | `TaskRowFactory.__set_relationships`__ is false.                                                          |
| unit  | saas_testkit | tests/unit/test_factories.py      | `test_user_row_build_reuses_hashed_password`                         | —       | Two user rows share one hash, and it starts with `$argon2`.                                               |
| unit  | saas_testkit | tests/unit/test_factories.py      | `test_user_row_build_keeps_username_within_column_limit`             | —       | Built username length is at most 64.                                                                      |
| unit  | saas_testkit | tests/unit/test_jwt.py            | `test_valid_token_decodes_with_lab_secret`                           | —       | A valid token decodes with the lab secret and has `sub`, `role`, and a future `exp`.                      |
| unit  | saas_testkit | tests/unit/test_jwt.py            | `test_expired_token_raises_expired_signature`                        | —       | An expired token raises `ExpiredSignatureError` under HS256.                                              |
| unit  | saas_testkit | tests/unit/test_jwt.py            | `test_tampered_token_raises_invalid_signature`                       | —       | A tampered token raises `InvalidSignatureError` under HS256.                                              |
| unit  | saas_testkit | tests/unit/test_jwt.py            | `test_alg_none_token_header_uses_none`                               | —       | An `alg_none` token header has `alg` `none`.                                                              |
| unit  | saas_testkit | tests/unit/test_jwt.py            | `test_alg_none_token_rejected_by_hs256`                              | —       | An `alg_none` token raises `InvalidTokenError` when decoded as HS256.                                     |
| unit  | saas_testkit | tests/unit/test_settings.py       | `test_blank_urls_are_unset`                                          | —       | Blank URL env vars are unset, and `INFRA=OFF` reads as `off`.                                             |
| unit  | saas_testkit | tests/unit/test_settings.py       | `test_settings_read_connection_urls`                                 | —       | Postgres, Redis, and Kafka env vars are read, and infra mode stays `auto`.                                |
| unit  | saas_testkit | tests/unit/test_settings.py       | `test_unknown_infra_mode_is_rejected`                                | —       | `INFRA=containers` raises `ValidationError`.                                                              |
| unit  | saas_testkit | tests/unit/test_settings.py       | `test_ui_url_is_one_origin`                                          | —       | Default `ui_url` is `http://127.0.0.1:5174`, and a trailing slash on `UI_URL` is stripped.                |
| unit  | saas_testkit | tests/unit/test_settings.py       | `test_postgres_image_matches_the_lab_major`                          | —       | `POSTGRES_IMAGE` is `postgres:15`.                                                                        |
| unit  | saas_testkit | tests/unit/test_settings.py       | `test_catalogue_covers_the_component_services`                       | —       | `SERVICES` is exactly the eight component services.                                                       |
| unit  | saas_testkit | tests/unit/test_settings.py       | `test_service_env_map_uses_one_jwt_secret`                           | —       | auth-service and api-gateway share one JWT secret, and each service env map has the catalogue keys.       |
| unit  | saas_testkit | tests/unit/test_settings.py       | `test_task_service_has_no_get_db_seam`                               | —       | task-service is module `app.main`, port 8000, with no DI seams, and its directory exists.                 |
| unit  | saas_testkit | tests/unit/test_compose_cli.py    | `test_wait_cli_parses_flags` x 4 cases                               | —       | `wait` maps `--wiremock-catch-all` and `--ensure-admin-token` onto `wait_for_stack`.                      |
| unit  | saas_testkit | tests/unit/test_compose_cli.py    | `test_boot_table_total_is_the_sequential_phases`                     | —       | The boot summary sums the phase rows and omits the `wait` phase.                                          |
| unit  | saas_testkit | tests/unit/test_package_import.py | `test_package_imports_when_installed_succeeds`                       | —       | `importlib` loads `saas_testkit`.                                                                         |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_worker_database_name_matches_the_visible_name`                 | —       | Worker database names are `test_<service>_<layer>_<worker>` with hyphens as underscores.                  |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_template_database_name_uses_the_alembic_head`                  | —       | Template name for head `0002` is `app_template_0002`, and the head read is `0002`.                        |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_quote_ident_rejects_unsafe_names`                              | —       | `quote_ident` quotes a safe name and rejects an unsafe one.                                               |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_db_urls_split_the_admin_url`                                   | —       | `DbUrls` splits host, port, database, user, password, and async and sync URLs.                            |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_redis_url_for_replaces_any_existing_index`                     | —       | `redis_url_for` sets the DB index and replaces an existing one.                                           |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_redis_url_for_rejects_indexes_past_the_default_database_count` | —       | Redis index 16 raises `ValueError`.                                                                       |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_redis_db_index_keeps_task_and_auth_apart`                      | —       | task-service workers use indexes 0–7 and auth-service workers use 8–15.                                   |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_redis_db_index_for_worker_zero_stays_in_range`                 | —       | Worker 0 for every catalogue service gets a Redis index from 0 through 15.                                |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_redis_db_index_rejects_an_index_above_15`                      | —       | auth-service worker 8 raises `ValueError`.                                                                |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_worker_index_maps_gw_and_master`                               | —       | `master` and `gw0` are 0, `gw3` is 3, and an unknown worker id raises `ValueError`.                       |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_infra_required_only_for_a_service_session_or_infra_on`         | —       | Infra starts for a selected service or `INFRA=on`, and stays off for `auto` without a service.            |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_shared_stack_layers_never_need_infra`                          | —       | `INFRA=on` does not start infra for integration, e2e_ui, smoke, or synthetic.                             |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_infra_round_trip`                                              | —       | `Infra` survives a dump and validate round trip, and `redis_url_for` sets the index.                      |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_install_service_paths_puts_shared_then_the_service_first`      | —       | `sys.path` gets `shared` then the service, and a second install does not duplicate `shared`.              |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_shared_stack_absolute_path_never_needs_infra`                  | —       | An absolute integration test path does not require infra.                                                 |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_import_service_app_rejects_a_foreign_package`                  | —       | Importing task-service while `app` is already auth-service raises `RuntimeError`.                         |
| unit  | saas_testkit | tests/unit/test_infra.py          | `test_import_service_app_accepts_the_selected_service`               | —       | Importing task-service returns the app object when `app` is already that service.                         |




### component


| Layer     | Service                    | File                                                           | Test                                                                              | Markers              | What it asserts                                                                                                                                                                           |
| --------- | -------------------------- | -------------------------------------------------------------- | --------------------------------------------------------------------------------- | -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_create_task_returns_created_status`                                         | —                    | Create returns 201 and status `created`.                                                                                                                                                  |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_create_task_publishes_task_created`                                         | —                    | Create publishes `task.created` with the same id, title, and status `created`.                                                                                                            |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_create_rejects_a_bad_title` x 5 cases                                       | —                    | An empty title, 256 characters, 10000 characters, a NUL byte, and a non-string each return 422.                                                                                           |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_create_accepts_a_title_at_the_length_limit`                                 | —                    | A 255-character title returns 201.                                                                                                                                                        |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_get_returns_the_task`                                                       | —                    | Get returns 200 and the created task.                                                                                                                                                     |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_unknown_task_returns_404`                                                   | —                    | An unknown id returns 404 and detail `Task not found`.                                                                                                                                    |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_get_rejects_a_bad_id`                                                       | —                    | A non-UUID id returns 422.                                                                                                                                                                |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_task_transition` x 6 cases                                                  | —                    | Start from `created` and complete from `in_progress` return 200 and publish `task.updated`; the other four return 409, keep the status, and match the expected detail.                    |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_transition_unknown_task_returns_404` x 2 cases                              | —                    | Start and complete of an unknown id return 404 and detail `Task not found`.                                                                                                               |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_second_get_is_served_from_redis`                                            | —                    | After the cached title is replaced, the next get returns that title.                                                                                                                      |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_transition_invalidates_the_cached_task` x 2 cases                           | —                    | Start and complete drop a stale cached title, and the next get returns the real title.                                                                                                    |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_create_invalidates_the_list_cache`                                          | —                    | Create drops the cached list: the new id is present and the sentinel id is not.                                                                                                           |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_get_reads_the_database_when_redis_is_down`                                  | —                    | When Redis `get` raises, get returns 200 and the database title.                                                                                                                          |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_create_publish_failure_is_a_logged_server_error`                            | —                    | A Kafka publish failure on create returns 500, `/metrics` contains status 500, and the error log includes `request_id`.                                                                   |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_lifespan_closes_redis`                                                      | —                    | Leaving the lifespan awaits `stop_redis` once.                                                                                                                                            |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_create_publish_failure_stores_nothing`                                      | xfail(strict) BUG-3  | A Kafka failure on create leaves no task with that title in the list.                                                                                                                     |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_start_publish_failure_keeps_the_previous_status`                            | xfail(strict) BUG-3  | A Kafka failure on start leaves the task `created`.                                                                                                                                       |
| component | task-service               | tests/component/task_service/test_tasks.py                     | `test_concurrent_start_succeeds_once`                                             | —                    | Eight concurrent starts yield one 200 and seven 409s.                                                                                                                                     |
| component | task-service               | tests/component/task_service/test_task_state_machine.py        | `test_task_lifecycle_state_machine`                                               | —                    | Allowed start and complete return 200 and change status; illegal ones return 409 and leave status and title. One case, Hypothesis 5 examples of 5 steps.                                  |
| component | auth-service               | tests/component/auth_service/test_auth.py                      | `test_login_issues_a_token_for_each_role` x 2 cases                               | —                    | Login for `user` and `admin` returns a bearer token whose claims are `sub`, `role`, and `exp` about `TOKEN_EXPIRE_MINUTES` out.                                                           |
| component | auth-service               | tests/component/auth_service/test_auth.py                      | `test_login_rejects_bad_credentials_with_the_same_body` x 2 cases                 | —                    | A wrong password and an unknown user both return 401 and detail `Invalid credentials`.                                                                                                    |
| component | auth-service               | tests/component/auth_service/test_auth.py                      | `test_login_rejects_missing_fields` x 3 cases                                     | —                    | A body missing both fields, the username, or the password returns 422.                                                                                                                    |
| component | auth-service               | tests/component/auth_service/test_auth.py                      | `test_me_accepts_only_a_valid_token` x 6 cases                                    | —                    | A valid token returns 200 with username and role; expired is 401 `Token expired`; tampered and `alg_none` start with `Invalid token:`; missing and malformed are 401 `Not authenticated`. |
| component | auth-service               | tests/component/auth_service/test_auth.py                      | `test_responses_omit_the_password_and_its_hash`                                   | —                    | Login and `/auth/me` JSON, and the token claims, omit the password and `hashed_password`.                                                                                                 |
| component | auth-service               | tests/component/auth_service/test_auth.py                      | `test_stored_password_hash_is_argon2`                                             | —                    | The stored hash starts with `$argon2`, and login returns 200.                                                                                                                             |
| component | auth-service               | tests/component/auth_service/test_auth.py                      | `test_ready_stays_ready_when_dependencies_are_down`                               | —                    | With Redis and the user lookup down, login returns 500 and `/ready` returns 200 status `ready`.                                                                                           |
| component | auth-service               | tests/component/auth_service/test_auth.py                      | `test_second_login_uses_the_user_cache`                                           | —                    | After the cached role is set to `admin`, the next token carries `admin` and the row stays `user`.                                                                                         |
| component | auth-service               | tests/component/auth_service/test_auth.py                      | `test_wrong_password_leaves_no_user_cache`                                        | —                    | A wrong password returns 401 and leaves no `user:{username}` entry.                                                                                                                       |
| component | auth-service               | tests/component/auth_service/test_auth.py                      | `test_user_cache_omits_the_password_hash`                                         | xfail(strict) BUG-4b | The login cache at `user:{username}` omits `hashed_password`.                                                                                                                             |
| component | auth-service               | tests/component/auth_service/test_auth.py                      | `test_login_works_when_redis_is_down`                                             | —                    | With Redis `get` and `set` down, login still returns 200 with `sub` and `role`.                                                                                                           |
| component | auth-service               | tests/component/auth_service/test_auth.py                      | `test_me_does_not_open_a_database_session`                                        | —                    | `/auth/me` with a valid token returns 200 and does not open a database session.                                                                                                           |
| component | api-gateway                | tests/component/api_gateway/test_gateway.py                    | `test_routes_a_prefix_to_its_upstream` x 4 cases                                  | —                    | `auth`, `tasks`, `tasks-item`, and `webhooks` return 200 marker `ok` and the matching upstream service and path.                                                                          |
| component | api-gateway                | tests/component/api_gateway/test_gateway.py                    | `test_open_routes_do_not_require_a_token` x 2 cases                               | —                    | `auth` and `webhooks` return 200 with no token.                                                                                                                                           |
| component | api-gateway                | tests/component/api_gateway/test_gateway.py                    | `test_tasks_reject_a_bad_token` x 4 cases                                         | —                    | Missing, expired, tampered, and `alg_none` tokens return 401 and are not proxied.                                                                                                         |
| component | api-gateway                | tests/component/api_gateway/test_gateway.py                    | `test_proxy_forwards_ordinary_headers_and_replaces_the_client_host`               | —                    | The upstream call omits `sentry-trace`, replaces the client host, and echoes host, baggage, traceparent, tracestate, `x-request-id`, and `x-lab-marker`.                                  |
| component | api-gateway                | tests/component/api_gateway/test_gateway.py                    | `test_upstream_status_and_body_pass_through` x 2 cases                            | —                    | Upstream 404 and 503 pass through with their marker body.                                                                                                                                 |
| component | api-gateway                | tests/component/api_gateway/test_gateway.py                    | `test_upstream_transport_failure_is_a_gateway_error` x 2 cases                    | —                    | A timeout is 504 `Downstream timeout`; a connection error is 502 `Downstream unavailable`.                                                                                                |
| component | api-gateway                | tests/component/api_gateway/test_gateway.py                    | `test_cors_allows_the_frontend_origins` x 3 cases                                 | —                    | `http://localhost:5173`, `http://127.0.0.1:5173`, and `http://localhost` are allowed origins.                                                                                             |
| component | api-gateway                | tests/component/api_gateway/test_gateway.py                    | `test_cors_rejects_an_unknown_origin`                                             | —                    | `http://evil.example` is not an allowed origin.                                                                                                                                           |
| component | webhook-receiver           | tests/component/webhook_receiver/test_inbound.py               | `test_inbound_returns_received`                                                   | —                    | Accept returns 200, status `received`, and the same event name.                                                                                                                           |
| component | webhook-receiver           | tests/component/webhook_receiver/test_inbound.py               | `test_inbound_publishes_webhook_inbound`                                          | —                    | Accept publishes `webhook.inbound` with that event and data.                                                                                                                              |
| component | webhook-receiver           | tests/component/webhook_receiver/test_inbound.py               | `test_inbound_rejects_an_invalid_body` x 3 cases                                  | —                    | A missing event, a non-string event, and a non-object data each return 422.                                                                                                               |
| component | webhook-receiver           | tests/component/webhook_receiver/test_inbound.py               | `test_publish_failure_returns_server_error`                                       | —                    | A Kafka publish failure returns 500 and detail `Internal server error`.                                                                                                                   |
| component | webhook-receiver           | tests/component/webhook_receiver/test_inbound.py               | `test_inbound_envelope_keeps_the_request_trace`                                   | —                    | The published envelope `trace_id` equals the request trace id.                                                                                                                            |
| component | external-service-simulator | tests/component/external_service_simulator/test_idempotency.py | `test_same_key_twice_returns_duplicate`                                           | —                    | The first call is 200 `received` with the payload; the same key again is 200 `duplicate`.                                                                                                 |
| component | external-service-simulator | tests/component/external_service_simulator/test_idempotency.py | `test_failed_attempt_is_not_recorded` x 2 cases                                   | —                    | A simulated failure is 500 `simulated_failure`, a custom failure is 503 with code 503, and the same key then returns 200 `received`.                                                      |
| component | webhook-dispatcher         | tests/component/webhook_dispatcher/test_delivery.py            | `test_webhook_posts_once_when_receiver_returns_2xx`                               | —                    | A 200 response is one POST, `Idempotency-Key` is the task id, the body is the payload, and nothing is slept.                                                                              |
| component | webhook-dispatcher         | tests/component/webhook_dispatcher/test_delivery.py            | `test_webhook_retries_with_backoff_when_delivery_fails` x 2 cases                 | —                    | A 500 and a request error each post three times with the same key and body, and the sleeps are 1.05s then 2.15s.                                                                          |
| component | webhook-dispatcher         | tests/component/webhook_dispatcher/test_delivery.py            | `test_webhook_dead_letters_when_retries_are_exhausted` x 2 cases                  | —                    | After a 500 or a request error, `webhook.dlq` is v1 with attempts 3, the error marker, and an aware timestamp.                                                                            |
| component | webhook-dispatcher         | tests/component/webhook_dispatcher/test_delivery.py            | `test_webhook_dead_letters_without_retry_when_receiver_returns_4xx`               | —                    | A 400 is one POST, no sleep, and a dead letter with attempts 1 whose error contains `400`.                                                                                                |
| component | webhook-dispatcher         | tests/component/webhook_dispatcher/test_delivery.py            | `test_webhook_posts_raw_json_when_message_is_legacy`                              | —                    | A legacy JSON message is one POST of that body, keyed by the task id, with no sleep.                                                                                                      |
| component | webhook-dispatcher         | tests/component/webhook_dispatcher/test_delivery.py            | `test_consumer_returns_when_message_is_poison` x 2 cases                          | —                    | Invalid JSON and non-UTF-8 produce no HTTP call and no Kafka send.                                                                                                                        |
| component | webhook-dispatcher         | tests/component/webhook_dispatcher/test_delivery.py            | `test_consumer_logs_and_returns_when_dlq_produce_fails`                           | —                    | A 400 whose DLQ produce raises still posts once, does not sleep, and logs one `kafka_produce_failed` for `webhook_dlq`.                                                                   |
| component | webhook-dispatcher         | tests/component/webhook_dispatcher/test_module.py              | `test_module_imports_after_service_env`                                           | —                    | The worker module name is `app.run`.                                                                                                                                                      |
| component | notification-worker        | tests/component/notification_worker/test_delivery.py           | `test_notification_sends_multipart_mail_when_a_task_is_created`                   | —                    | One `multipart/alternative` mail contains the title in text and html, subject, from, and to come from settings, and `emails_total` `success` increments.                                  |
| component | notification-worker        | tests/component/notification_worker/test_delivery.py           | `test_notification_sends_the_next_message_when_smtp_fails` x 2 cases              | —                    | `SMTPException` counts as `smtp_error` and `OSError` as `connection_error`, and the next message is still sent.                                                                           |
| component | notification-worker        | tests/component/notification_worker/test_delivery.py           | `test_notification_sends_only_the_valid_mail_when_the_previous_message_is_poison` | —                    | A poison message then a valid task sends one mail for that task.                                                                                                                          |
| component | notification-worker        | tests/component/notification_worker/test_delivery.py           | `test_notification_sends_mail_when_message_is_legacy`                             | —                    | A legacy JSON message sends one mail for that task.                                                                                                                                       |
| component | notification-worker        | tests/component/notification_worker/test_module.py             | `test_module_imports_after_service_env`                                           | —                    | The worker module name is `app.worker`.                                                                                                                                                   |
| component | scheduler-worker           | tests/component/scheduler_worker/test_cleanup.py               | `test_cleanup_deletes_only_completed_tasks_older_than_the_threshold`              | clean_db             | With a 5-minute cutoff, only the completed task just inside it is deleted, and the result is `deleted` 1.                                                                                 |
| component | scheduler-worker           | tests/component/scheduler_worker/test_cleanup.py               | `test_cleanup_deletes_nothing_when_the_threshold_is_zero`                         | clean_db             | A zero threshold returns `deleted` 0 and `skipped` true, and the old completed task stays.                                                                                                |
| component | scheduler-worker           | tests/component/scheduler_worker/test_replay.py                | `test_replay_is_final_when_the_receiver_returns_an_http_error` x 2 cases          | —                    | A 400 and a 500 are each one POST with no `Idempotency-Key` and the original payload.                                                                                                     |
| component | scheduler-worker           | tests/component/scheduler_worker/test_replay.py                | `test_replay_retries_when_the_request_fails`                                      | —                    | `httpx.RequestError` retries with `max_retries` 5, so six posts, none with `Idempotency-Key`.                                                                                             |
| component | scheduler-worker           | tests/component/scheduler_worker/test_replay.py                | `test_replay_retries_when_the_receiver_returns_5xx`                               | xfail(strict) BUG-12 | A 500 replay is posted `max_retries` + 1 times.                                                                                                                                           |
| component | scheduler-worker           | tests/component/scheduler_worker/test_module.py                | `test_module_imports_after_service_env`                                           | —                    | The worker module name is `app.core.celery`.                                                                                                                                              |




### contract


| Layer    | Service                    | File                                                            | Test                                                   | Markers | What it asserts                                                                                                                            |
| -------- | -------------------------- | --------------------------------------------------------------- | ------------------------------------------------------ | ------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| contract | —                          | tests/contract/events/test_event_schemas.py                     | `test_event_schema_matches_snapshot` x 4 cases         | —       | Live JSON schema for `task_created`, `task_updated`, `webhook_inbound`, and `webhook_dlq` matches the snapshot.                            |
| contract | —                          | tests/contract/events/test_legacy_unknown.py                    | `test_legacy_message_maps_to_unknown` x 6 cases        | —       | A non-v1 message parses as event type `unknown`, the expected body, and no trace id.                                                       |
| contract | task-service               | tests/contract/events/task_service/test_produced.py             | `test_produced_task_created_matches_snapshot`          | —       | A produced `task.created` envelope has no errors against `task_created.schema.json`. Collects only for `--service task-service`.           |
| contract | task-service               | tests/contract/events/task_service/test_produced.py             | `test_produced_task_updated_matches_snapshot`          | —       | A produced `task.updated` envelope has no errors against `task_updated.schema.json`. Collects only for `--service task-service`.           |
| contract | webhook-receiver           | tests/contract/events/webhook_receiver/test_produced.py         | `test_produced_webhook_inbound_matches_snapshot`       | —       | A produced `webhook.inbound` envelope has no errors against `webhook_inbound.schema.json`. Collects only for `--service webhook-receiver`. |
| contract | five HTTP services         | tests/contract/http/test_openapi.py                             | `test_openapi_document_is_valid` x 5 services          | —       | `GET /openapi.json` returns 200 and the document validates.                                                                                |
| contract | five HTTP services         | tests/contract/http/test_openapi.py                             | `test_openapi_matches_snapshot` x 5 services           | —       | The live document, with `servers` removed, matches `contracts/openapi/<service>.json`.                                                     |
| contract | five HTTP services         | tests/contract/http/test_schemathesis.py                        | `test_generated_calls_match_openapi` x 5 services      | —       | Generated calls stay inside the OpenAPI contract. Skips for `api-gateway` and `external-service-simulator`.                                |
| contract | task-service               | tests/contract/http/task_service/test_consumer.py               | `test_created_task_matches_consumer_model`             | —       | Create returns 201 and the body validates as `Task`.                                                                                       |
| contract | auth-service               | tests/contract/http/auth_service/test_consumer.py               | `test_token_matches_consumer_model`                    | —       | Login returns 200 and the body validates as `TokenResponse`.                                                                               |
| contract | auth-service               | tests/contract/http/auth_service/test_consumer.py               | `test_login_with_a_nul_username_is_not_a_server_error` | —       | A NUL byte in the username returns a status under 500.                                                                                     |
| contract | auth-service               | tests/contract/http/auth_service/test_consumer.py               | `test_me_matches_consumer_model`                       | —       | `/auth/me` returns 200 and the body validates as `UserInfo`.                                                                               |
| contract | webhook-receiver           | tests/contract/http/webhook_receiver/test_consumer.py           | `test_inbound_receipt_matches_consumer_model`          | —       | The inbound receipt validates as `InboundReceipt`.                                                                                         |
| contract | external-service-simulator | tests/contract/http/external_service_simulator/test_consumer.py | `test_received_webhook_matches_consumer_model`         | —       | Receive returns 200 and the body validates as `SimulatorReceipt`.                                                                          |
| contract | api-gateway                | tests/contract/http/api_gateway/test_consumer.py                | `test_proxied_body_matches_consumer_model`             | —       | A proxied tasks call returns 200 and the body validates as `ProxiedBody`.                                                                  |




### integration


| Layer       | Service                                        | File                                                  | Test                                                            | Markers | What it asserts                                                                                                            |
| ----------- | ---------------------------------------------- | ----------------------------------------------------- | --------------------------------------------------------------- | ------- | -------------------------------------------------------------------------------------------------------------------------- |
| integration | auth-service, task-service                     | tests/integration/services/test_auth_chain.py         | `test_login_creates_a_task_and_reads_it`                        | —       | Admin login returns 200, create returns 201 with status `created`, and get returns that same task.                         |
| integration | nginx, auth-service                            | tests/integration/services/test_nginx_edge.py         | `test_login_burst_without_a_bearer_is_not_limited`              | —       | Ten admin logins with no bearer all return 200.                                                                            |
| integration | nginx, api-gateway                             | tests/integration/services/test_nginx_edge.py         | `test_foreign_host_with_forwarded_headers_reaches_the_gateway`  | —       | `/health` with a foreign Host and forwarded headers returns 200 `ok` and echoes `X-Request-ID`.                            |
| integration | external-service-simulator, webhook-receiver   | tests/integration/scenarios/test_inbound_event.py     | `test_triggered_event_is_published`                             | —       | A triggered event is published on `webhook.inbound` with the same event name and data.                                     |
| integration | external-service-simulator                     | tests/integration/scenarios/test_inbound_event.py     | `test_trigger_event_is_accepted`                                | —       | Trigger returns 202 and status `triggered`.                                                                                |
| integration | task-service, kafka, mailhog, wiremock         | tests/integration/scenarios/test_lifecycle_effects.py | `test_created_task_reaches_kafka_mail_and_webhooks`             | —       | Create, start, and complete show up in Kafka and mail, and the three webhook calls share the task id as `Idempotency-Key`. |
| integration | webhook-dispatcher, wiremock                   | tests/integration/scenarios/test_webhook_retry.py     | `test_webhook_retries_then_delivers`                            | —       | A 503, 503, 200 stub sequence records three calls with those statuses.                                                     |
| integration | webhook-dispatcher, scheduler-worker, wiremock | tests/integration/scenarios/test_webhook_retry.py     | `test_permanent_failure_is_replayed_without_an_idempotency_key` | slow    | A 400 delivery dead-letters with `attempts` 1, then a later call has no `Idempotency-Key`.                                 |




### e2e_ui

Collection ids are `[chromium]`. One browser id, so these are not `x N`. `anonymous` is not in the marker column.


| Layer  | Service                | File                                      | Test                                                  | Markers  | What it asserts                                                                                                 |
| ------ | ---------------------- | ----------------------------------------- | ----------------------------------------------------- | -------- | --------------------------------------------------------------------------------------------------------------- |
| e2e_ui | frontend, task-service | tests/e2e_ui/task_lifecycle/test_board.py | `test_created_task_stays_in_each_column_after_reload` | critical | After each drag and reload the card stays in that column, and the API status is `in_progress` then `completed`. |
| e2e_ui | frontend               | tests/e2e_ui/test_login.py                | `test_login_with_seeded_credentials_opens_the_board`  | critical | Seeded credentials open the board.                                                                              |
| e2e_ui | frontend               | tests/e2e_ui/test_login.py                | `test_login_with_a_wrong_password_shows_an_error`     | —        | A wrong password shows the invalid-credentials error.                                                           |
| e2e_ui | frontend               | tests/e2e_ui/test_login.py                | `test_board_without_a_session_redirects_to_login`     | —        | Opening the board with no session shows the login page.                                                         |




### smoke

Health and login are parametrized. The collection footer is `1 test`.


| Layer | Service                                 | File                      | Test                                                     | Markers | What it asserts                                                                                |
| ----- | --------------------------------------- | ------------------------- | -------------------------------------------------------- | ------- | ---------------------------------------------------------------------------------------------- |
| smoke | api-gateway, external-service-simulator | tests/smoke/test_smoke.py | `test_health_through_the_edge_is_ok` x 2 cases           | —       | `/health` and `/external/health` return 200 and body status `ok`.                              |
| smoke | auth-service                            | tests/smoke/test_smoke.py | `test_login_for_a_seeded_role_returns_a_token` x 2 cases | —       | `admin` and `user` login return a bearer token, and `/auth/me` matches that username and role. |
| smoke | task-service                            | tests/smoke/test_smoke.py | `test_created_task_is_readable`                          | —       | Create returns 201, and get returns the same id and title.                                     |
| smoke | TBD                                     | tests/smoke/test_smoke.py | `test_metrics_are_reachable`                             | —       | `GET /metrics` returns 200.                                                                    |
| smoke | frontend                                | tests/smoke/test_smoke.py | `test_frontend_returns_ok`                               | —       | The frontend returns 200.                                                                      |




### synthetic

No pytest markers. One iteration against `http://nginx`.


| Layer     | Service                           | File                          | Test            | Markers | What it asserts                                                                                                                                                                                 |
| --------- | --------------------------------- | ----------------------------- | --------------- | ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| synthetic | nginx, auth-service, task-service | synthetic/k6/critical_path.js | `critical_path` | —       | Login is 200, create is 201 with the sent title, read is 200 with that id and title, start is `in_progress`, and complete is `completed`. Each step check rate is 1 and p(95) is under 3000 ms. |


