"""Bounded retries for transient Gemini failures."""
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone
import random
import time

import httpx
from google import genai
from google.genai import errors, types

TRANSIENT = {500, 502, 503, 504}

def retry_delay(error, attempt):
    response = getattr(error, "response", None)
    headers = getattr(response, "headers", {}) or {}
    try:
        requested = float(headers.get("retry-after", 0))
    except (ValueError, TypeError):
        try:
            requested = max(0, (parsedate_to_datetime(headers["retry-after"]) - datetime.now(timezone.utc)).total_seconds())
        except (KeyError, ValueError, TypeError, OverflowError):
            requested = 0
    delay = max(requested, (2 ** attempt) + random.uniform(0, 0.5))
    return delay if delay <= 20 else None

def generate(model, contents, config, key):
    client = genai.Client(api_key=key, http_options=types.HttpOptions(
        api_version="v1beta", timeout=120000,
        retry_options=types.HttpRetryOptions(attempts=1)))
    try:
        for attempt in range(2):
            try:
                return client.models.generate_content(model=model, contents=contents, config=config)
            except (errors.APIError, httpx.TransportError) as error:
                transient = isinstance(error, httpx.TransportError) or getattr(error, "code", None) in TRANSIENT
                delay = retry_delay(error, attempt)
                if not transient or attempt == 1 or delay is None:
                    raise
                time.sleep(delay)
    finally:
        close = getattr(client, 'close', None)
        if close:
            close()
