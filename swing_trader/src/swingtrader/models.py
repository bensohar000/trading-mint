from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass
class Signal:
    symbol: str
    strategy: str
    direction: str
    status: str
    timestamp: str
    last_price: float
    confidence: float
    rationale: list[str]
    entry_trigger: str
    invalidation: str
    target_idea: str
    data_quality: str = "underlying-only; options contract not selected"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()
