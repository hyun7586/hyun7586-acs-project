"""Data passed between stages (docs/architecture.md)."""
from dataclasses import dataclass


@dataclass
class Move:
    ticker: str
    change_pct: float
    gap_pct: float
    volume_ratio: float
    trend_label: str = "n/a"  # G1


@dataclass
class Split:
    ticker: str
    market_pct: float
    sector_pct: float
    own_pct: float


@dataclass
class Issue:
    ticker: str
    id: str
    source: str
    kind: str
    title: str
    url: str
    published_at: str  # ISO 8601, UTC


@dataclass
class Tagged:
    issue: Issue
    category: str  # direct / sector / macro / unrelated / unclassified
    quote: str = ""
    confidence: float = 0.0
