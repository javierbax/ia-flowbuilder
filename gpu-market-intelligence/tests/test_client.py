import logging

import pytest

from conftest import FakeMarket, make_client, make_offer
from gpumi.client import ApiError, QuotaExceeded
from gpumi.logs import RedactingJsonFormatter


def q():
    return {"gpu_name": {"eq": "H100 SXM"}, "limit": 10}


def test_retries_server_errors_and_network_errors(settings):
    m = FakeMarket([make_offer(1, 1)])
    m.failures = ["500", "network", "500"]
    r = make_client(settings, m).search_offers(q())
    assert len(r.offers) == 1 and r.attempts == 4


def test_quota_exceeded_is_not_retried(settings):
    m = FakeMarket([make_offer(1, 1)])
    m.failures = ["quota"]
    with pytest.raises(QuotaExceeded) as e:
        make_client(settings, m).search_offers(q())
    assert e.value.reset_at.year == 2030
    assert len(m.requests) == 1


def test_gives_up(settings):
    m = FakeMarket([])
    m.failures = ["500"] * 10
    with pytest.raises(ApiError):
        make_client(settings, m).search_offers(q())
    assert len(m.requests) == settings.max_retries


def test_auth_header_and_key_never_logged(settings):
    m = FakeMarket([])
    c = make_client(settings, m)
    assert c.session.headers["Authorization"] == "Bearer test-secret-key-123"
    fmt = RedactingJsonFormatter(["test-secret-key-123"])
    rec = logging.LogRecord("x", logging.INFO, "f", 1, "sent Authorization: Bearer test-secret-key-123", None, None)
    out = fmt.format(rec)
    assert "test-secret-key-123" not in out and "***" in out
