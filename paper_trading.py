from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.bot import BotInstance
from app.models.risk_setting import RiskSetting
from app.models.trade import Trade
from app.services.binance_paper import BinancePaperAdapter
from app.services.signals import SignalEngine


class PaperTradingService:
    @staticmethod
    def _compute_quantity(balance: float, price: float, risk_pct: float) -> float:
        risk_value = max(balance * (risk_pct / 100), 10)
        return round(risk_value / max(price, 1), 6)

    @staticmethod
    def _strategy_signal(strategy: str, symbol: str, timeframe: str) -> tuple[str, dict]:
        candles = BinancePaperAdapter.get_klines(symbol=symbol, timeframe=timeframe, limit=120)
        if strategy == "rsi_bb":
            return SignalEngine.rsi_bb(candles)
        return SignalEngine.ema_crossover(candles)

    @staticmethod
    def run_cycle(db: Session, bot: BotInstance) -> dict:
        risk = db.query(RiskSetting).filter(RiskSetting.bot_id == bot.id).first()
        if not risk:
            risk = RiskSetting(bot_id=bot.id)
            db.add(risk)
            db.commit()
            db.refresh(risk)

        signal, metrics = PaperTradingService._strategy_signal(bot.strategy, bot.symbol, bot.timeframe)
        price = float(metrics["price"])
        bot.last_signal = signal

        if signal == "HOLD":
            db.add(bot)
            db.commit()
            return {
                "bot_id": bot.id,
                "signal": signal,
                "metrics": metrics,
                "paper_balance": round(bot.paper_balance, 2),
                "message": "No trade opened. Strategy stayed flat.",
            }

        quantity = PaperTradingService._compute_quantity(bot.paper_balance, price, risk.risk_per_trade_pct)
        direction = 1 if signal == "BUY" else -1
        tp_move = risk.take_profit_pct / 100
        sl_move = risk.stop_loss_pct / 100
        realized_move = (tp_move * 0.7) - (sl_move * 0.35)
        exit_price = round(price * (1 + direction * realized_move), 2)
        pnl = round((exit_price - price) * quantity * direction, 2)
        bot.paper_balance = round(bot.paper_balance + pnl, 2)

        trade = Trade(
            bot_id=bot.id,
            symbol=bot.symbol,
            side=signal,
            strategy=bot.strategy,
            signal=signal,
            entry_price=price,
            exit_price=exit_price,
            quantity=quantity,
            pnl=pnl,
            status="CLOSED",
            notes=str(metrics),
            closed_at=datetime.now(timezone.utc),
        )
        db.add(trade)
        db.add(bot)
        db.commit()
        db.refresh(bot)

        return {
            "bot_id": bot.id,
            "signal": signal,
            "metrics": metrics,
            "entry_price": price,
            "exit_price": exit_price,
            "quantity": quantity,
            "pnl": pnl,
            "paper_balance": bot.paper_balance,
        }
