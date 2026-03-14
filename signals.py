from __future__ import annotations

from statistics import mean

from app.services.binance_paper import Candle


class SignalEngine:
    @staticmethod
    def _ema(values: list[float], period: int) -> list[float]:
        multiplier = 2 / (period + 1)
        ema_values = [values[0]]
        for value in values[1:]:
            ema_values.append((value - ema_values[-1]) * multiplier + ema_values[-1])
        return ema_values

    @staticmethod
    def _rsi(values: list[float], period: int = 14) -> float:
        gains: list[float] = []
        losses: list[float] = []
        for current, previous in zip(values[1:], values[:-1]):
            delta = current - previous
            gains.append(max(delta, 0))
            losses.append(abs(min(delta, 0)))
        avg_gain = mean(gains[-period:]) if any(gains[-period:]) else 0.0001
        avg_loss = mean(losses[-period:]) if any(losses[-period:]) else 0.0001
        rs = avg_gain / avg_loss if avg_loss else 0
        return 100 - (100 / (1 + rs))

    @staticmethod
    def _bollinger(values: list[float], period: int = 20) -> tuple[float, float, float]:
        window = values[-period:]
        mid = mean(window)
        variance = sum((x - mid) ** 2 for x in window) / len(window)
        stdev = variance ** 0.5
        return mid - 2 * stdev, mid, mid + 2 * stdev

    @staticmethod
    def ema_crossover(candles: list[Candle]) -> tuple[str, dict]:
        closes = [c.close for c in candles]
        fast = SignalEngine._ema(closes, 9)
        slow = SignalEngine._ema(closes, 21)
        last_fast, prev_fast = fast[-1], fast[-2]
        last_slow, prev_slow = slow[-1], slow[-2]
        signal = "HOLD"
        if prev_fast <= prev_slow and last_fast > last_slow:
            signal = "BUY"
        elif prev_fast >= prev_slow and last_fast < last_slow:
            signal = "SELL"
        return signal, {
            "fast_ema": round(last_fast, 2),
            "slow_ema": round(last_slow, 2),
            "price": closes[-1],
        }

    @staticmethod
    def rsi_bb(candles: list[Candle]) -> tuple[str, dict]:
        closes = [c.close for c in candles]
        rsi = SignalEngine._rsi(closes, 14)
        lower, middle, upper = SignalEngine._bollinger(closes, 20)
        price = closes[-1]
        signal = "HOLD"
        if price <= lower and rsi < 35:
            signal = "BUY"
        elif price >= upper and rsi > 65:
            signal = "SELL"
        return signal, {
            "rsi": round(rsi, 2),
            "bb_lower": round(lower, 2),
            "bb_mid": round(middle, 2),
            "bb_upper": round(upper, 2),
            "price": price,
        }
