"""Emails one-time codes. Settings come from secrets, never from the repo. Either:

- Google Apps Script (apps_script/Code.gs): MEDICYCLE_MAIL_URL and MEDICYCLE_MAIL_TOKEN, or
- SMTP with TLS: MEDICYCLE_SMTP_USER, MEDICYCLE_SMTP_PASSWORD (for Gmail: an app password) and, optionally,
  MEDICYCLE_SMTP_HOST (default smtp.gmail.com) and MEDICYCLE_SMTP_PORT (default 465).

The script is used when both are set."""
import json
import smtplib
import ssl
import urllib.request
from email.message import EmailMessage
from urllib.parse import urlparse

from services.common import ServiceError, read_secret


def _script():
    url = str(read_secret("MEDICYCLE_MAIL_URL") or "").strip()
    token = str(read_secret("MEDICYCLE_MAIL_TOKEN") or "").strip()
    return (url, token) if url and token else None


def configured():
    return bool(_script() or (read_secret("MEDICYCLE_SMTP_USER") and read_secret("MEDICYCLE_SMTP_PASSWORD")))


def daily_limit():
    """Stay under Gmail's daily caps: about 100 emails from a script, 500 over SMTP."""
    return 90 if _script() else 300


def send_code(to, code, minutes):
    if _script():
        _send_via_script(to, code)
    else:
        _send_smtp(to, "Your MediCycle code",
                   f"Your MediCycle verification code is {code}\n\n"
                   f"It works once and expires in {minutes} minutes. Never share it.\n"
                   "If you did not request this, you can ignore this email.\n")


_SCRIPT_ERRORS = {
    "unauthorized": "The email script refused the request: MEDICYCLE_MAIL_TOKEN must match the script's SECRET.",
    "bad_email": "Enter a valid email address.",
    "rate_limited": "Too many codes were sent to that address. Try again in an hour.",
    "daily_limit": "Today's email limit was reached. Try again tomorrow.",
}


def _send_via_script(to, code):
    url, token = _script()
    parts = urlparse(url)
    if parts.scheme != "https" or parts.hostname != "script.google.com" or not parts.path.endswith("/exec"):
        raise ServiceError("MEDICYCLE_MAIL_URL must be the https://script.google.com/…/exec address.")
    request = urllib.request.Request(url, data=json.dumps({"token": token, "to": to, "code": code}).encode(),
                                     headers={"Content-Type": "application/json"})
    # Apps Script answers with a redirect to the result, which urllib follows.
    with urllib.request.urlopen(request, timeout=30) as response:
        raw = response.read().decode("utf-8", "replace")
    try:
        result = json.loads(raw)
    except ValueError:
        raise ServiceError("The email script isn't public yet: deploy it with “Who has access” set to Anyone.")
    if not result.get("ok"):
        raise ServiceError(_SCRIPT_ERRORS.get(result.get("error"), "We couldn't send the email. Try again later."))


def _send_smtp(to, subject, body):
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
