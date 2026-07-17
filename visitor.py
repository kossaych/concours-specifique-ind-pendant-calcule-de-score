"""
visitor.py
----------
Anonymous visitor identification and device-info extraction.
No accounts, no login: a random UUID stored in a long-lived cookie is the
only identifier we keep, and it cannot be traced back to a real identity
without pairing it with browser cookies the visitor controls.
"""

import uuid
from datetime import datetime, timezone

from flask import request
from user_agents import parse as parse_user_agent

VISITOR_COOKIE_NAME = "visitor_id"
VISITOR_COOKIE_MAX_AGE = 60 * 60 * 24 * 365  # one year, in seconds


def get_or_create_visitor_id():
    """
    Return (visitor_id, is_new).
    is_new tells the caller whether it must set the cookie on the response.
    """
    visitor_id = request.cookies.get(VISITOR_COOKIE_NAME)
    if visitor_id:
        return visitor_id, False
    return str(uuid.uuid4()), True


def get_client_ip():
    """
    Best-effort client IP. Respects X-Forwarded-For when the app sits
    behind a reverse proxy (common in production deployments), falling
    back to the direct remote address otherwise.
    """
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr or "unknown"


def get_device_info():
    """
    Parse the request's User-Agent header into browser / OS / device-type
    fields, plus capture the visitor's preferred language.
    """
    ua_string = request.headers.get("User-Agent", "")
    ua = parse_user_agent(ua_string)

    if ua.is_mobile or ua.is_tablet:
        device_type = "Mobile"
    else:
        device_type = "Desktop"

    accept_language = request.headers.get("Accept-Language", "")
    preferred_language = accept_language.split(",")[0].strip() if accept_language else "unknown"

    return {
        "user_agent": ua_string,
        "browser": f"{ua.browser.family} {ua.browser.version_string}".strip(),
        "operating_system": f"{ua.os.family} {ua.os.version_string}".strip(),
        "device_type": device_type,
        "language": preferred_language,
    }


def build_tracking_fields(visitor_id: str) -> dict:
    """Assemble the common tracking columns shared by every school table."""
    info = get_device_info()
    return {
        "datetime": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "visitor_uuid": visitor_id,
        "ip_address": get_client_ip(),
        "user_agent": info["user_agent"],
        "browser": info["browser"],
        "operating_system": info["operating_system"],
        "language": info["language"],
        "device_type": info["device_type"],
    }
