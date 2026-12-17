"""Fetching over HTTPS with retries, and a small download cache.

Standard library only. Client errors (4xx) are not retried: a refused or missing
resource will not appear on the second try, and hammering a host that said no is rude.
"""

from __future__ import annotations

import http.client
import time
import urllib.error
import urllib.request
from pathlib import Path

USER_AGENT = "humanitarian-research (+https://github.com/VaishGajaraj/humanitarian)"


def fetch(url: str, *, body: bytes | None = None, headers: dict | None = None, retries: int = 3,
          backoff_base: float = 2.0, timeout: float = 120.0, sleep=time.sleep) -> bytes:
    request_headers = {"User-Agent": USER_AGENT, **(headers or {})}
    last = None
    for attempt in range(retries + 1):
        try:
            request = urllib.request.Request(url, data=body, headers=request_headers)
            with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 (https hosts named by callers)
                return response.read()
        except urllib.error.HTTPError as error:
            if 400 <= error.code < 500:
                raise
            last = error
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.IncompleteRead) as error:
            # IncompleteRead: the connection dropped mid-body; a fresh request usually succeeds
            last = error
        if attempt < retries:
            sleep(backoff_base ** (attempt + 1))
    raise RuntimeError(f"gave up after {retries + 1} tries: {url}") from last


def fetch_cached(url: str, cache: Path, *, fetcher=fetch, **kwargs) -> Path:
    """Download once into ``cache`` (written atomically) and return the path."""

    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache.with_suffix(cache.suffix + ".part")
        tmp.write_bytes(fetcher(url, **kwargs))
        tmp.replace(cache)
    return cache
