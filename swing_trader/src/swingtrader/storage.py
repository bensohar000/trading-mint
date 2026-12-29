import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

from swingtrader.models import Signal


class SignalStore:
    def __init__(self, database_path: str):
        path = Path(database_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = str(path)
        with sqlite3.connect(self.path) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                symbol TEXT NOT NULL,
                strategy TEXT NOT NULL,
                status TEXT NOT NULL,
                direction TEXT NOT NULL,
                payload TEXT NOT NULL
            )""")

    def save(self, signal: Signal, cooldown_minutes: int = 30) -> bool:
        """Persist every scan; return True only when this signal merits a fresh alert.

        Identical signal states are throttled per symbol/strategy/direction for a cooldown
        window so a 5-minute poll does not spam Discord.
        """
        payload = json.dumps(signal.to_dict(), sort_keys=True)
        now = datetime.now(timezone.utc)
        cutoff = (now - timedelta(minutes=cooldown_minutes)).isoformat()
        with sqlite3.connect(self.path) as db:
            recent = db.execute(
                "SELECT 1 FROM signals WHERE symbol=? AND strategy=? AND status=? AND direction=? AND timestamp>=? LIMIT 1",
                (signal.symbol, signal.strategy, signal.status, signal.direction, cutoff),
            ).fetchone()
            db.execute("INSERT INTO signals(timestamp,symbol,strategy,status,direction,payload) VALUES(?,?,?,?,?,?)",
                       (signal.timestamp, signal.symbol, signal.strategy, signal.status, signal.direction, payload))
        return recent is None
