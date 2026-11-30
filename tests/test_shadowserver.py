"""Shadowserver collector: request signing, scrubbing, row handling (no network)."""
import hashlib
import hmac
import json

import pytest

from snapshot.collect import shadowserver as ss


class FakeResp:
    def __init__(self, status, payload):
        self.status_code, self._p, self.url = status, payload, ""

    def json(self):
        return self._p


class FakeSession:
    def __init__(self, answers):
        self.answers, self.calls = list(answers), []

    def post(self, url, data=None, headers=None, timeout=None):
        self.calls.append((url, data, headers))
        return self.answers.pop(0)


def test_signature_matches_documented_openssl_example():
    # The wiki's example signs the exact body bytes with HMAC-SHA256 and sends the hex digest.
    body = b'{ "apikey": "0123456789" }'
    assert ss.sign(body, "secret") == hmac.new(b"secret", body, hashlib.sha256).hexdigest()


def test_call_posts_signed_body_with_key_first():
    s = FakeSession([FakeResp(200, {"pong": "ok"})])
    assert ss.call("test/ping", None, key="K", secret="S", session=s) == {"pong": "ok"}
    url, data, headers = s.calls[0]
    assert url == "https://transform.shadowserver.org/api2/test/ping"
    assert json.loads(data) == {"apikey": "K"} and data.startswith(b'{"apikey"')
    assert headers["HMAC2"] == ss.sign(data, "S")


def test_bad_method_refused_and_errors_not_retried():
    with pytest.raises(ValueError):
        ss.call("../x", key="K", secret="S", session=FakeSession([]))
    with pytest.raises(ss.ShadowserverError):
        ss.call("reports/stats", key="K", secret="S", session=FakeSession([FakeResp(403, {})]))


def test_scrub_removes_host_fields_and_ips():
    x = {"ip": "1.2.3.4", "geo": "US", "count": 5, "note": "seen at 10.0.0.1", "rows": [{"hostname": "a", "tag": "cve-1"}]}
    assert ss.scrub(x) == {"geo": "US", "count": 5, "note": "[removed]", "rows": [{"tag": "cve-1"}]}


def test_rows_from_shapes():
    assert ss.rows_from([["date", "count"], ["2026-10-01", 3]]) == [{"date": "2026-10-01", "count": 3}]
    assert ss.rows_from({"data": [{"a": 1}]}) == [{"a": 1}]
    assert ss.rows_from([]) == []


def test_fetch_fills_fields_and_drops_host_columns(monkeypatch):
    monkeypatch.setattr(ss.time, "sleep", lambda s: None)
    s = FakeSession([FakeResp(200, [{"date": "2026-10-01", "geo": "US", "unique_ips": 9, "ip": "1.2.3.4"}]),
                     FakeResp(500, {}), FakeResp(500, {}), FakeResp(500, {})])
    q = [{"measure": "exposure", "method": "scan/stats", "fields": {"tag": "{tag}", "date": "{start}:{end}"}}]
    table, summary = ss.fetch(["CVE-2026-1", "CVE-2026-2"], "2026-10-01", "2026-12-31",
                              key="K", secret="S", queries=q, session=s)
    sent = json.loads(s.calls[0][1])
    assert sent == {"apikey": "K", "tag": "cve-2026-1", "date": "2026-10-01:2026-12-31"}
    assert list(table.columns) == ["measure", "cve_id", "date", "geo", "unique_ips"]
    assert summary["calls"] == 2 and summary["errors"] == 1 and summary["host_fields_dropped"] == 1


def test_credentials_needed(monkeypatch):
    monkeypatch.delenv("SHADOWSERVER_API_KEY", raising=False)
    monkeypatch.delenv("SHADOWSERVER_API_SECRET", raising=False)
    with pytest.raises(ss.ShadowserverError):
        ss.credentials()


def test_config_starts_empty_and_valid():
    assert ss.load_queries() == []


def test_dashboard_probe_stops_on_refusal(tmp_path, monkeypatch):
    from snapshot.research import shadowserver_probe as sp
    monkeypatch.setattr(sp.time, "sleep", lambda s: None)

    class R:
        def __init__(self, status, text):
            self.status_code, self.text, self.content, self.headers = status, text, text.encode(), {}

    class S:
        def __init__(self):
            self.urls = []

        def get(self, url, headers=None, timeout=None):
            self.urls.append(url)
            assert "ticket z25efzfv" in headers["User-Agent"]
            if len(self.urls) == 1:
                return R(200, '<script>fetch("/statistics/data.json?x=1")</script> seen at 10.0.0.1')
            return R(429, "slow down")

    s = S()
    res = sp.dashboard(tmp_path, session=s, pause=0)
    assert len(s.urls) == 2 and res["stopped"].startswith("refused: 429")   # never retried
    saved = (tmp_path / "page-cve-2025-5777-0.html").read_text()
    assert "10.0.0.1" not in saved and "[removed]" in saved
