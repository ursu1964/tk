from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_ENV: str = "local"
    DEFAULT_TENANT_ID: str = "default"

    POSTGRES_USER: str = "sre"
    POSTGRES_PASSWORD: str = "change-me"
    POSTGRES_HOST: str = "db"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "sre"

    EMAIL_PROVIDER: str = "mock"
    EMAIL_FROM_ADDRESS: str = "noreply@example.local"

    SMTP_HOST: str | None = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_USE_TLS: bool = True

    OUTBOUND_WORKER_ENABLED: bool = True
    OUTBOUND_POLL_INTERVAL_SECONDS: int = 15
    OUTBOUND_MAX_BATCH_SIZE: int = 10
    OUTBOUND_WORKER_ENVIRONMENT: str = "local"
    OUTBOUND_WORKER_PARTITION: str = "all"
    OUTBOUND_WORKER_PARTITIONS: int = 1

    AGENT_HEARTBEAT_ENABLED: bool = True
    AGENT_HEARTBEAT_INTERVAL_SECONDS: int = 300

    TEMPORAL_ENABLED: bool = False
    TEMPORAL_HOST: str = "temporal:7233"
    TEMPORAL_NAMESPACE: str = "default"
    TEMPORAL_TASK_QUEUE: str = "sre-task-queue"
    TEMPORAL_WORKFLOW_TIMEOUT_SECONDS: int = 300

    PROMETHEUS_URL: str | None = None
    PROMETHEUS_TIMEOUT_SECONDS: int = 5
    GRAFANA_URL: str | None = None
    ALERTMANAGER_URL: str | None = None
    OBSERVABILITY_DASHBOARD_PATH: str = "/d/platform-overview"

    MCP_CMDB_URL: str | None = None
    MCP_TICKETING_URL: str | None = None
    MCP_OBSERVABILITY_URL: str | None = None
    MCP_TIMEOUT_SECONDS: int = 5

    EMBEDDING_PROVIDER: str = "hash"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_API_BASE_URL: str = "https://api.openai.com/v1"
    EMBEDDING_API_KEY: str | None = None
    EMBEDDING_TIMEOUT_SECONDS: int = 20

    KUBERNETES_ENABLED: bool = False
    KUBERNETES_API_SERVER: str | None = "https://kubernetes.default.svc"
    KUBERNETES_NAMESPACE: str = "default"
    KUBERNETES_TOKEN_PATH: str = "/var/run/secrets/kubernetes.io/serviceaccount/token"
    KUBERNETES_CA_CERT_PATH: str = "/var/run/secrets/kubernetes.io/serviceaccount/ca.crt"
    KUBERNETES_INSECURE_SKIP_TLS_VERIFY: bool = False
    KUBERNETES_DEFAULT_DEPLOYMENT: str = "api"

    SLACK_WEBHOOK_URL: str | None = None
    SLACK_WEBHOOK_TIMEOUT_SECONDS: int = 10

    AUTH_ENABLED: bool = False
    AUTH_DEFAULT_ROLE: str = "viewer"
    AUTH_JWT_ISSUER: str | None = None
    AUTH_JWT_AUDIENCE: str | None = None
    AUTH_JWT_ALGORITHMS: str = "HS256"
    AUTH_JWT_SECRET: str | None = None
    AUTH_JWT_PUBLIC_KEY: str | None = None

    @property
    def DATABASE_URL(self) -> str:
        if self.APP_ENV in {"test", "testing"}:
            return "sqlite+pysqlite:////tmp/tk_platform_api_test.sqlite"
        return (
            f"postgresql://{self.POSTGRES_USER}:"
            f"{self.POSTGRES_PASSWORD}@"
            f"{self.POSTGRES_HOST}:"
            f"{self.POSTGRES_PORT}/"
            f"{self.POSTGRES_DB}"
        )


settings = Settings()
