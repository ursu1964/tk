from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage


class MockEmailAdapter:
    def send_email(self, *, subject: str, body_html: str, recipients: list[str], metadata: dict | None = None) -> dict:
        return {
            "status": "delivered",
            "provider": "mock",
            "recipient_count": len(recipients),
            "message_id": "mock-message-id",
        }


class SMTPEmailAdapter:
    def send_email(self, *, subject: str, body_html: str, recipients: list[str], metadata: dict | None = None) -> dict:
        host = os.getenv("REPORT_OUTBOUND_SMTP_HOST")
        if not host:
            raise RuntimeError("REPORT_OUTBOUND_SMTP_HOST is not configured")

        port = int(os.getenv("REPORT_OUTBOUND_SMTP_PORT", "587"))
        username = os.getenv("REPORT_OUTBOUND_SMTP_USERNAME")
        password = os.getenv("REPORT_OUTBOUND_SMTP_PASSWORD")
        from_address = os.getenv("REPORT_OUTBOUND_SMTP_FROM", username or "noreply@example.local")
        use_tls = os.getenv("REPORT_OUTBOUND_SMTP_USE_TLS", "true").lower() != "false"

        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = from_address
        message["To"] = ", ".join(recipients)
        message.set_content("This email requires HTML-capable client.")
        message.add_alternative(body_html, subtype="html")

        with smtplib.SMTP(host, port, timeout=10) as client:
            if use_tls:
                client.starttls()
            if username and password:
                client.login(username, password)
            client.send_message(message)

        return {
            "status": "delivered",
            "provider": "smtp",
            "recipient_count": len(recipients),
            "message_id": "smtp-message-id",
        }
