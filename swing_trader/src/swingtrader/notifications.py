import requests

from swingtrader.models import Signal


def send_discord(webhook_url: str, signal: Signal) -> None:
    if not webhook_url:
        return
    if signal.status not in {"WATCH", "INSUFFICIENT_DATA"}:
        return
    color = 0xF0B232 if signal.status == "WATCH" else 0x808080
    fields = [
        {"name": "Strategy", "value": signal.strategy, "inline": True},
        {"name": "Direction", "value": signal.direction, "inline": True},
        {"name": "Status", "value": signal.status, "inline": True},
        {"name": "Underlying price", "value": f"${signal.last_price:,.2f}", "inline": True},
        {"name": "Research confidence", "value": f"{signal.confidence:.0%}" if signal.confidence else "Not scored", "inline": True},
        {"name": "Entry condition", "value": signal.entry_trigger[:1024], "inline": False},
        {"name": "Invalidation", "value": signal.invalidation[:1024], "inline": True},
        {"name": "Target idea", "value": signal.target_idea[:1024], "inline": True},
        {"name": "Why", "value": "\n".join(f"• {x}" for x in signal.rationale)[:1024], "inline": False},
        {"name": "Data limitations", "value": signal.data_quality[:1024], "inline": False},
    ]
    response = requests.post(webhook_url, json={
        "username": "Swing Research Agent",
        "embeds": [{"title": f"{signal.symbol} — {signal.direction} candidate", "color": color,
                    "timestamp": signal.timestamp, "fields": fields,
                    "footer": {"text": "Research alert only • Paper mode • Not an order"}}],
        "allowed_mentions": {"parse": []},
    }, timeout=15)
    response.raise_for_status()
