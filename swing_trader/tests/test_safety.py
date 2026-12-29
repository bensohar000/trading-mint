import pytest
from swingtrader.config import Settings


def test_live_mode_is_rejected():
    settings = Settings(alpaca_api_key="x", alpaca_secret_key="y", alpaca_paper=False)
    with pytest.raises(RuntimeError, match="paper mode"):
        settings.validate_safety()
