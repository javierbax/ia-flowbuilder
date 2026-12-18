"""Read-only Vast.ai offer-search client.

Only POST /bundles/ (offer search) is used. It creates nothing and costs nothing.
"""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from datetime import datetime, timezone

import requests

from .config import Settings
from .logs import log

logger = logging.getLogger("gpumi.client")


class QuotaExceeded(Exception):
    """Daily search row quota exhausted; do not retry before reset_at."""

    def __init__(self, reset_at: datetime, body: str):
        super().__init__(f"search quota exhausted until {reset_at.isoformat()}")
        self.reset_at = reset_at
        self.body = body


class ApiError(Exception):
    pass


@dataclass
class SearchResult:
    offers: list[dict]
    status: int
    elapsed_s: float
    attempts: int
    headers: dict


def next_utc_midnight(now: datetime | None = None) -> datetime:
    now = now or datetime.now(timezone.utc)
    return datetime.fromtimestamp((int(now.timestamp()) // 86400 + 1) * 86400, timezone.utc)


def _quota_reset(resp: requests.Response) -> datetime:
    reset = resp.headers.get("X-Ratelimit-Reset")
    try:
        return datetime.fromtimestamp(float(reset), timezone.utc)
    except (TypeError, ValueError):
        return next_utc_midnight()


def is_quota_exceeded(resp: requests.Response) -> bool:
    if resp.status_code != 429:
        return False
    try:
        return resp.json().get("error") == "search_quota_exceeded"
    except ValueError:
        return "search_quota_exceeded" in resp.text


class VastClient:
    def __init__(self, settings: Settings, session_factory=requests.Session, sleep=time.sleep):
        self.s = settings
        self._session_factory = session_factory
        self._sleep = sleep
        self.session = self._new_session()
        self.calls = 0

    def _new_session(self) -> requests.Session:
        sess = self._session_factory()
        sess.headers["User-Agent"] = "gpu-market-intelligence/0.2"
        if self.s.api_key:
            sess.headers["Authorization"] = f"Bearer {self.s.api_key}"
        return sess

    def search_offers(self, query: dict) -> SearchResult:
        url = f"{self.s.api_url}/bundles/"
        delay = 2.0
        last_err = None
        for attempt in range(1, self.s.max_retries + 1):
            t0 = time.monotonic()
            try:
                resp = self.session.post(url, json=query, timeout=self.s.request_timeout)
            except requests.RequestException as e:
                # A stalled keep-alive connection was seen in Phase 1: start a fresh session.
                last_err = f"{type(e).__name__}"
                log(logger, logging.WARNING, "network_error", attempt=attempt, error=last_err)
                self.session = self._new_session()
                self._sleep(delay)
                delay = min(delay * 2, 120)
                continue
            finally:
                self.calls += 1
            elapsed = time.monotonic() - t0
            if is_quota_exceeded(resp):
                raise QuotaExceeded(_quota_reset(resp), resp.text[:300])
            if resp.status_code == 429 or resp.status_code >= 500:
                retry_after = resp.headers.get("Retry-After")
                wait = float(retry_after) if retry_after and retry_after.isdigit() and int(retry_after) <= 120 else delay
                log(logger, logging.WARNING, "http_retry", attempt=attempt, status=resp.status_code, wait_s=wait,
                    body=resp.text[:120])
                self._sleep(wait)
                delay = min(delay * 2, 120)
                last_err = f"HTTP {resp.status_code}"
                continue
            if resp.status_code != 200:
                raise ApiError(f"HTTP {resp.status_code}: {resp.text[:300]}")
            try:
                body = resp.json()
                offers = body["offers"]
            except (ValueError, KeyError) as e:
                raise ApiError(f"unexpected response shape: {e}") from e
            self._sleep(self.s.request_pause_seconds)
            keep = {k: v for k, v in resp.headers.items() if k.lower().startswith("x-ratelimit")}
            return SearchResult(offers=offers, status=200, elapsed_s=elapsed, attempts=attempt, headers=keep)
        raise ApiError(f"gave up after {self.s.max_retries} attempts ({last_err})")
