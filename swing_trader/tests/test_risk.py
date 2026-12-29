from swingtrader.config import Settings
from swingtrader.risk import risk_snapshot


def test_default_5000_risk_budget():
    settings = Settings(account_size=5000, risk_per_trade=0.005, max_daily_loss=0.015)
    snapshot = risk_snapshot(settings)
    assert snapshot.max_risk_dollars == 25.00
    assert snapshot.max_daily_loss_dollars == 75.00
    assert snapshot.mode == "PAPER_ONLY"
