from __future__ import annotations
import os, smtplib
from email.message import EmailMessage
import httpx

class Notifier:
    def send(self, subject: str, body: str) -> None:
        channel = os.getenv("NOTIFY_CHANNEL", "none").lower()
        if channel == "email": self._email(subject, body)
        elif channel == "teams": httpx.post(os.environ["TEAMS_WEBHOOK_URL"], json={"text": body}, timeout=20).raise_for_status()
        elif channel == "slack": httpx.post(os.environ["SLACK_WEBHOOK_URL"], json={"text": body}, timeout=20).raise_for_status()

    def _email(self, subject: str, body: str) -> None:
        message = EmailMessage(); message["Subject"] = subject; message["From"] = os.environ["REPORT_FROM"]; message["To"] = os.environ["REPORT_TO"]; message.set_content(body)
        with smtplib.SMTP(os.environ["SMTP_HOST"], int(os.getenv("SMTP_PORT", "587"))) as server:
            server.starttls(); server.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"]); server.send_message(message)
