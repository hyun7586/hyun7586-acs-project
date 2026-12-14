"""G3: news and other issues; issue ID per ADR 007."""
import hashlib
import json
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from .models import Issue

TRACKING = ("utm_", "guccounter", "fbclid", "gclid", "ncid")


def issue_id(url):
    """Hash of the normalized URL. Frozen once collection starts (ADR 007)."""
    p = urlsplit(url.strip())
    query = urlencode(sorted((k, v) for k, v in parse_qsl(p.query) if not k.startswith(TRACKING)))
    norm = urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), query, ""))
    return hashlib.sha256(norm.encode()).hexdigest()[:16]


def fetch(cfg, date):
    """Raw issues. stub: fixture data, replaced by yfinance/RSS/SEC in G3."""
    if cfg["data_source"] != "fixture":
        raise NotImplementedError("live issues come with G3")
    items = json.loads((cfg["_root"] / cfg["fixture"]).read_text())["issues"]
    return [dict(i, id=issue_id(i["url"])) for i in items]


def from_raw(raw):
    return [Issue(**i) for i in raw]
