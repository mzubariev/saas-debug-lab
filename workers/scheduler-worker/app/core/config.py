from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    service_name: str = "scheduler-worker"
    log_level: str = "INFO"

    otlp_endpoint: str = "http://otel-collector:4317"

    metrics_port: int = 9100

    # Sentry error tracking. Leave empty to disable.
    sentry_dsn: str = ""

    # Celery broker and result backend (lab uses Redis DB 2).
    celery_broker_url: str
    celery_result_backend: str

    # Postgres — used by cleanup_old_tasks.
    postgres_host: str
    postgres_port: int = 5432
    postgres_db: str
    postgres_user: str
    postgres_password: str

    # Kafka — used by retry_failed_webhooks to drain the DLQ topic.
    kafka_bootstrap_servers: str

    # Webhook delivery target — used by retry_failed_webhooks.
    # Should match webhook-dispatcher's WEBHOOK_URL so retried events
    # reach the same endpoint as the original delivery attempts.
    webhook_url: str
    webhook_timeout: int = 10

    # Beat intervals (seconds). Current lab cadence: DLQ replay every 60s, cleanup every 300s.
    dlq_replay_interval_seconds: float = 60.0
    cleanup_interval_seconds: float = 300.0

    # Tasks completed more than this many minutes ago will be deleted by
    # cleanup_old_tasks. Set to 0 to disable deletion.
    cleanup_completed_tasks_minutes: int = 5

    @computed_field
    @property
    def postgres_dsn(self) -> str:
        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


# fields are loaded from env by BaseSettings
settings = Settings()  # pyright: ignore[reportCallIssue]
