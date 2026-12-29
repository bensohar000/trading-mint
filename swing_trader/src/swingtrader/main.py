import logging
import time

from apscheduler.schedulers.blocking import BlockingScheduler

from swingtrader.config import Settings
from swingtrader.data.alpaca_client import AlpacaMarketData
from swingtrader.notifications import send_discord
from swingtrader.risk import risk_snapshot
from swingtrader.storage import SignalStore
from swingtrader.strategies import evaluate_all
from swingtrader.universe import WATCHLIST


def main() -> None:
    settings = Settings()
    settings.validate_safety()
    logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO),
                        format="%(asctime)s %(levelname)s %(message)s")
    log = logging.getLogger("swingtrader")
    market_data = AlpacaMarketData(settings)
    store = SignalStore(settings.database_path)
    risk = risk_snapshot(settings)
    log.info("Starting PAPER-ONLY scanner | universe=%s | poll=%sm | simulated capital=$%.2f | risk/trade=$%.2f",
             WATCHLIST, settings.poll_minutes, risk.account_size, risk.max_risk_dollars)

    def scan() -> None:
        for symbol in WATCHLIST:
            try:
                bars = market_data.bars(symbol, days=5)
                if bars.empty:
                    log.warning("No bars returned for %s", symbol)
                    continue
                from swingtrader.indicators import enrich
                signals = evaluate_all(symbol, enrich(bars))
                for signal in signals:
                    is_new = store.save(signal)
                    if is_new:
                        log.info("%s %s %s %s", symbol, signal.strategy, signal.direction, signal.status)
                        send_discord(settings.discord_webhook_url, signal)
            except Exception:
                log.exception("Scan failed for %s", symbol)

    scan()  # Run once at startup, then every configured interval.
    scheduler = BlockingScheduler(timezone="America/Chicago")
    scheduler.add_job(scan, "interval", minutes=settings.poll_minutes, max_instances=1,
                      coalesce=True, misfire_grace_time=60)
    scheduler.start()


if __name__ == "__main__":
    main()
