from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    alpaca_api_key: str = ""
    alpaca_secret_key: str = ""
    alpaca_paper: bool = True
    discord_webhook_url: str = ""
    account_size: float = 5_000.0
    risk_per_trade: float = 0.005
    max_daily_loss: float = 0.015
    poll_minutes: int = 5
    data_feed: str = "iex"
    database_path: str = "data/trading.db"
    log_level: str = "INFO"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    def validate_safety(self) -> None:
        if not self.alpaca_paper:
            raise RuntimeError("Safety stop: this project only supports paper mode.")
        if not self.alpaca_api_key or not self.alpaca_secret_key:
            raise RuntimeError("Set ALPACA_API_KEY and ALPACA_SECRET_KEY in .env")
        if not 0 < self.risk_per_trade <= 0.01:
            raise ValueError("RISK_PER_TRADE must be >0 and <=1% for this research build")
        if self.poll_minutes < 1:
            raise ValueError("POLL_MINUTES must be at least 1")
