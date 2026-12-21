"""Shared service helpers: safe error handling that never leaks internals."""
import functools
import logging
import os
import sqlite3

logger = logging.getLogger(__name__)

UNAVAILABLE_MESSAGE = "The service is temporarily unavailable. Try again later."
UNEXPECTED_MESSAGE = "Something went wrong. Nothing was saved or confirmed."


class ServiceError(ValueError):
    """A problem the user can fix; the message is safe to display."""


def read_secret(name):
    value = os.environ.get(name)
    if value:
        return value
    try:  # Streamlit secrets (Streamlit Cloud → App settings → Secrets)
        import streamlit as st
        return st.secrets.get(name)
    except Exception:
        return None


def safe(fn):
    """Turn exceptions into {"ok": False, "errors": [...]} without exposing details."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except ValueError as exc:  # includes ServiceError and repository rule violations
            return {"ok": False, "errors": [str(exc)]}
        except sqlite3.Error:
            logger.exception("Database error in %s", fn.__name__)
            return {"ok": False, "errors": [UNAVAILABLE_MESSAGE]}
        except Exception:
            logger.exception("Unexpected error in %s", fn.__name__)
            return {"ok": False, "errors": [UNEXPECTED_MESSAGE]}
    return wrapper
