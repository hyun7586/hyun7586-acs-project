"""Main screen (docs/specs/cli-main-screen.md). Status data is pure and tested; drawing is below."""
from datetime import datetime
from zoneinfo import ZoneInfo

from . import config, llm


def status(cfg, now=None):
    """Facts for the status panel. models is None when Ollama is unreachable; the token is never included."""
    now = now or datetime.now(ZoneInfo("America/New_York"))
    raw = sorted((cfg["_root"] / cfg["paths"]["raw"]).glob("*.json"))
    try:
        have = llm.installed(cfg)
        models = {n: n in have for n in (cfg["model"]["main"], cfg["model"]["compare"])}
    except OSError:  # URLError, timeouts and refused connections are all OSError
        models = None
    return {
        "et_now": now.strftime("%Y-%m-%d %H:%M ET"),
        "last_collect": raw[-1].stem if raw else None,
        "models": models,
        "telegram": bool(config.env("TELEGRAM_BOT_TOKEN") and config.env("TELEGRAM_CHAT_ID")),
        "watchlist": [s["ticker"] for s in cfg["watchlist"]],
    }


# ---- drawing -------------------------------------------------------------------------------

from rich.console import Console, Group  # noqa: E402
from rich.live import Live  # noqa: E402
from rich.markdown import Markdown  # noqa: E402
from rich.panel import Panel  # noqa: E402
from rich.table import Table  # noqa: E402
from rich.text import Text  # noqa: E402

from . import pipeline  # noqa: E402

BANNER = "STOCK BRIEFING AGENT"
MARKS = {"pending": ("·", "dim"), "running": ("▶", "yellow"), "done": ("✔", "green"), "fail": ("✘", "red")}
MENU = [("Run today's brief", "run", "r"), ("Collect data now", "collect", "c"),
        ("View latest brief", "view", "v"), ("Check models", "check", "m"), ("Quit", "quit", "q")]


class RunBoard:
    """Per-stage state for the live progress panel. `on` is a pipeline Event."""

    def __init__(self, stages):
        self.rows = {s: ("pending", "") for s in stages}
        self.failed = None

    def on(self, stage, status, detail=""):
        self.rows[stage] = ({"start": "running"}.get(status, status), detail)
        if status == "fail":
            self.failed = f"{stage}: {detail}"

    def __rich__(self):
        t = Table.grid(padding=(0, 2))
        for stage, (st, detail) in self.rows.items():
            mark, style = MARKS[st]
            t.add_row(Text(mark, style=style), Text(stage, style=style), Text(detail, style="dim"))
        return Panel(t, title="progress", border_style="red" if self.failed else "cyan")


def status_panel(s):
    models = "Ollama unreachable" if s["models"] is None else \
        "  ".join(f"{n} {'✔' if ok else '✘ missing'}" for n, ok in s["models"].items())
    t = Table.grid(padding=(0, 2))
    for k, v in (("Time", s["et_now"]), ("Last collect", s["last_collect"] or "never"),
                 ("Models", models), ("Telegram", "set" if s["telegram"] else "not set"),
                 ("Watchlist", " ".join(s["watchlist"]))):
        t.add_row(Text(k, style="bold"), v)
    return Panel(t, title="status", border_style="cyan")


def latest_brief(cfg):
    briefs = sorted((cfg["_root"] / cfg["paths"]["briefs"]).glob("*.md"))
    return briefs[-1] if briefs else None


def run_menu_action(cfg, action, console):
    """Do one menu action, draw it, return a one-line message. Never raises on expected failures."""
    date = pipeline.today_et()
    if action == "view":
        path = latest_brief(cfg)
        if not path:
            return "No brief yet. Choose Run today's brief."
        console.print(Markdown(path.read_text()))
        return f"showing {path.name}"
    if action == "check":
        try:
            with console.status("asking the models (can take a minute)..."):
                rows = llm.check(cfg)
        except OSError:
            return "Ollama unreachable. Start it with: ollama serve"
        for name, digest, secs, reply in rows:
            console.print(f"{name:12} {digest:12} {secs:>6}  {reply}")
        return "models checked"
    stages = ["collect"] if action == "collect" else \
        ["measure", "split", *[f"classify:{s['ticker']}" for s in cfg["watchlist"]], "render"]
    board = RunBoard(stages)
    try:
        with Live(board, console=console, refresh_per_second=8) as live:
            def on(stage, status, detail=""):
                board.on(stage, status, detail)
                live.refresh()
            if action == "collect":
                _, new = pipeline.do_collect(cfg, date, on)
                return f"collected, {new} new issues"
            path, _ = pipeline.do_run(cfg, date, on)
    except SystemExit:
        return "No raw data yet. Choose Collect data now first."
    except KeyboardInterrupt:
        return "interrupted"
    except Exception as e:  # the board already shows which stage failed
        return f"failed: {e}"
    console.print(Markdown(path.read_text()))
    return f"brief -> {path}"


def main_screen(cfg):
    import questionary
    console = Console()
    while True:
        console.clear()
        console.print(Panel(Text(BANNER, style="bold cyan", justify="center"), subtitle="measures the move, never the cause"))
        console.print(status_panel(status(cfg)))
        choice = questionary.select("What now?", choices=[
            questionary.Choice(title, value=v, shortcut_key=k) for title, v, k in MENU], use_shortcuts=True).ask()
        if choice in (None, "quit"):  # None = Ctrl-C
            return
        console.print(run_menu_action(cfg, choice, console), style="bold")
        questionary.press_any_key_to_continue().ask()  # returns None on any key, so its value says nothing
