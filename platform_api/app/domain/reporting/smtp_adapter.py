from __future__ import annotations

import smtplib
from email.message import EmailMessage


class SMTPEmailAdapter:
    def __init__(
        self,
        *,
        host: str | None,
        port: int,
        username: str | None,
        password: str | None,
        use_tls: bool,
        from_address: str,
    ) -> None:
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.use_tls = use_tls
        self.from_address = from_address

    def send_email(self, *, subject: str, body_html: str, recipients: list[str], metadata: dict | None = None) -> dict:
        if not self.host:
            raise RuntimeError("SMTP host is not configured")

        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = self.from_address
        message["To"] = ", ".join(recipients)
        message.set_content("This email requires an HTML-capable client.")
        message.add_alternative(body_html, subtype="html")

        with smtplib.SMTP(self.host, self.port, timeout=20) as client:
            if self.use_tls:
                client.starttls()
            if self.username:
                client.login(self.username, self.password or "")
            client.send_message(message)

        return {
            "status": "delivered",
            "provider": "smtp",
            "recipient_count": len(recipients),
            "message_id": metadata.get("job_id") if metadata else None,
        }
