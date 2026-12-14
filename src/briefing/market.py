"""G2: split a stock's move into market / sector / own parts."""
from .models import Split


def split(cfg, moves):
    # ponytail: plain subtraction; beta-weighted split is a G2 decision
    mkt = moves[cfg["market_etfs"][0]].change_pct
    out = {}
    for s in cfg["watchlist"]:
        stock, sector = moves[s["ticker"]].change_pct, moves[s["sector_etf"]].change_pct
        out[s["ticker"]] = Split(s["ticker"], mkt, round(sector - mkt, 2), round(stock - sector, 2))
    return out
