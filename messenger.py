import os
import smtplib
from email.message import EmailMessage

import requests


def send_email(subject: str, text_body: str, html_body: str) -> dict[str, str]:
    """Send an email to yourself over SMTP.

    Uses an app password rather than your normal account password. For Gmail,
    set EMAIL_SMTP_SERVER to smtp.gmail.com and generate an app password in your
    Google account security settings (2-step verification must be on). Reads
    credentials from the environment (see .env.example).
    """
    email_address = os.environ.get("EMAIL_ADDRESS")
    smtp_server = os.environ.get("EMAIL_SMTP_SERVER")
    app_password = os.environ.get("EMAIL_APP_PASSWORD")

    msg = EmailMessage()
    msg["From"] = email_address
    msg["To"] = email_address
    msg["Subject"] = subject
    msg.set_content(text_body)
    msg.add_alternative(html_body, subtype="html")

    with smtplib.SMTP(smtp_server, 587) as server:
        server.starttls()
        server.login(email_address, app_password)
        server.send_message(msg)

    return {"status": "sent"}


PUSHOVER_URL = "https://api.pushover.net/1/messages.json"


def push(message: str) -> None:
    """Send a short push notification via Pushover.

    Not used by the default pipeline, but handy if you would rather be notified
    on your phone than by email. Reads PUSHOVER_USER and PUSHOVER_TOKEN from the
    environment.
    """
    payload = {
        "user": os.environ.get("PUSHOVER_USER"),
        "token": os.environ.get("PUSHOVER_TOKEN"),
        "message": message,
    }
    requests.post(PUSHOVER_URL, data=payload)
