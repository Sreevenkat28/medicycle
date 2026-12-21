"""Sends email over SMTP with TLS. Settings come from secrets, never from the repo:
MEDICYCLE_SMTP_USER, MEDICYCLE_SMTP_PASSWORD (for Gmail: an app password) and, optionally,
MEDICYCLE_SMTP_HOST (default smtp.gmail.com) and MEDICYCLE_SMTP_PORT (default 465)."""
import smtplib
import ssl
from email.message import EmailMessage

from services.common import read_secret


def configured():
    return bool(read_secret("MEDICYCLE_SMTP_USER") and read_secret("MEDICYCLE_SMTP_PASSWORD"))


def send(to, subject, body):
    user = str(read_secret("MEDICYCLE_SMTP_USER")).strip()
    password = str(read_secret("MEDICYCLE_SMTP_PASSWORD"))
    host = str(read_secret("MEDICYCLE_SMTP_HOST") or "smtp.gmail.com").strip()
    port = int(read_secret("MEDICYCLE_SMTP_PORT") or 465)
    if host == "smtp.gmail.com":
        password = "".join(password.split())  # Google displays app passwords with spaces
    message = EmailMessage()
    message["From"], message["To"], message["Subject"] = f"MediCycle <{user}>", to, subject
    message.set_content(body)
    context = ssl.create_default_context()
    if port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=15, context=context) as smtp:
            smtp.login(user, password)
            smtp.send_message(message)
    else:
        with smtplib.SMTP(host, port, timeout=15) as smtp:
            smtp.starttls(context=context)
            smtp.login(user, password)
            smtp.send_message(message)
