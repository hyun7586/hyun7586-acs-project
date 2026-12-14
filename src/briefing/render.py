"""G5: Markdown brief in the golden-sample layout (docs/specs/brief-format.md).
Every number here comes from code (ADR 001)."""
from datetime import date as Date

SECTIONS = [("direct", "Direct"), ("sector", "Sector"), ("macro", "Macro"),
            ("uncertain", "Uncertain"), ("unclassified", "Unclassified (G4 not built yet)")]


def f(x):
    return f"{x:+.1f}%"


def brief(cfg, date, moves, splits, tagged):
    d = Date.fromisoformat(date)
    sample = " · **SAMPLE DATA (fixture)**" if cfg["data_source"] == "fixture" else ""
    out = [f"# Stock Briefing — {date} ({d:%a})", "",
           f"Window: previous close → {date} close (16:00 ET) · "
           f"Watchlist: {len(cfg['watchlist'])} stocks{sample}", "",
           "## Market overview", "| Index | Move |", "|---|---|"]
    out += [f"| {t} | {f(moves[t].change_pct)} |" for t in cfg["market_etfs"]]
    for t in sorted(splits, key=lambda t: -abs(moves[t].change_pct)):
        m, s = moves[t], splits[t]
        out += ["", f"## {t} — {f(m.change_pct)} · {m.trend_label}",
                f"- Gap {f(m.gap_pct)} · volume {m.volume_ratio:.1f}× 20-day avg",
                f"- Split: market {f(s.market_pct)} · sector {f(s.sector_pct)} · own {f(s.own_pct)}"]
        mine = [x for x in tagged if x.issue.ticker == t]
        if not mine:
            out += ["", "_No issues in the window._"]
        for key, title in SECTIONS:
            items = [x for x in mine if x.category == key]
            if items:
                out += ["", f"**{title}**"] + [f"- {x.issue.title} [{x.issue.source}]({x.issue.url})" for x in items]
    out += ["", "---", "Market moves and related issues only. Not financial advice; no buy/sell recommendations.", ""]
    return "\n".join(out)


def short(cfg, date, moves, splits):
    """Plain Telegram text: one line per stock."""
    lines = [f"Stock Briefing {date}",
             "Market: " + " · ".join(f"{t} {f(moves[t].change_pct)}" for t in cfg["market_etfs"]), ""]
    for t in sorted(splits, key=lambda t: -abs(moves[t].change_pct)):
        s = splits[t]
        lines.append(f"{t} {f(moves[t].change_pct)} (mkt {f(s.market_pct)} · sector {f(s.sector_pct)} · own {f(s.own_pct)})")
    return "\n".join(lines + ["", "Not financial advice."])
