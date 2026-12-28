from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    service_name: str = "notification-worker"
    kafka_bootstrap_servers: str
    log_level: str = "INFO"

    otlp_endpoint: str = "http://otel-collector:4317"

    metrics_port: int = 9100

    # SMTP delivery settings. Host comes from SMTP_HOST (lab: Toxiproxy → MailHog).
    smtp_host: str
    smtp_port: int = 11025
    smtp_use_tls: bool = False  # Implicit TLS from first byte (port 465)
    smtp_use_starttls: bool = False  # Upgrade plain connection to TLS (port 587)
    smtp_username: str = ""
    smtp_password: str = ""

    # Email addresses used in every outbound notification.
    email_from: str = "notifications@saas-debug-lab.local"
    email_to: str = "change-me@emailhook.site"

    sentry_dsn: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


# fields are loaded from env by BaseSettings
settings = Settings()  # pyright: ignore[reportCallIssue]
