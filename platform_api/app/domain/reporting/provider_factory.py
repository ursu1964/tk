from __future__ import annotations

from app.core.config import settings
from app.domain.reporting.outbound_email import MockEmailAdapter
from app.domain.reporting.smtp_adapter import SMTPEmailAdapter


def build_email_adapter():
    if settings.EMAIL_PROVIDER == "smtp":
        return SMTPEmailAdapter(
            host=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USERNAME,
            password=settings.SMTP_PASSWORD,
            use_tls=settings.SMTP_USE_TLS,
            from_address=settings.EMAIL_FROM_ADDRESS,
        )

    return MockEmailAdapter()
