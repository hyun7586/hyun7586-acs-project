"""Local model access (ADR 006). S0: health check only; grows into the G4 client."""
import json
import time
import urllib.request


def _call(host, path, body=None, timeout=120):
    req = urllib.request.Request(host + path, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def installed(cfg):
    """name -> digest of the models Ollama has (no model call). Raises OSError if unreachable."""
    return {x["name"]: x["digest"] for x in _call(cfg["model"]["host"], "/api/tags", timeout=3)["models"]}


def check(cfg):
    """For each configured model: installed?, digest, seconds for one tiny call."""
    m = cfg["model"]
    installed_ = installed(cfg)
    rows = []
    for name in (m["main"], m["compare"]):
        if name not in installed_:
            rows.append((name, "MISSING", "-", "-"))
            continue
        t = time.time()
        r = _call(m["host"], "/api/chat", {
            "model": name, "stream": False, "think": False, "keep_alive": 0,
            "messages": [{"role": "user", "content": 'Reply with JSON {"ok": true}'}],
            "options": {"num_ctx": m["num_ctx"], "temperature": m["temperature"], "seed": m["seed"]},
        }, timeout=m["timeout_s"])
        reply = r["message"]["content"].strip()
        try:
            ok = json.loads(reply) == {"ok": True}
        except ValueError:
            ok = False
        # ponytail: no `format` schema, Ollama 0.40.6 returns 501 for these nvfp4 models; we parse and check instead
        rows.append((name, installed_[name][:12], f"{time.time() - t:.1f}s", "json ok" if ok else f"bad: {reply[:40]}"))
    return rows
