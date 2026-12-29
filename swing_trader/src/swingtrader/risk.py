from dataclasses import dataclass

from swingtrader.config import Settings


@dataclass(frozen=True)
class RiskSnapshot:
    account_size: float
    max_risk_dollars: float
    max_daily_loss_dollars: float
    mode: str = "PAPER_ONLY"


def risk_snapshot(settings: Settings) -> RiskSnapshot:
    return RiskSnapshot(
        account_size=settings.account_size,
        max_risk_dollars=round(settings.account_size * settings.risk_per_trade, 2),
        max_daily_loss_dollars=round(settings.account_size * settings.max_daily_loss, 2),
    )
