from __future__ import annotations

import math
import random
from dataclasses import dataclass


@dataclass
class Candle:
    close: float
    high: float
    low: float


class BinancePaperAdapter:
    """Deterministic pseudo-market data adapter shaped like a Binance paper feed."""

    @staticmethod
    def get_klines(symbol: str, timeframe: str = "15m", limit: int = 120) -> list[Candle]:
        seed = sum(ord(ch) for ch in f"{symbol}:{timeframe}:{limit}")
        rng = random.Random(seed)
        base = 65000.0 if symbol.upper().startswith("BTC") else 3200.0 if symbol.upper().startswith("ETH") else 100.0
        drift = 0.0008 if symbol.upper().startswith("BTC") else 0.00035
        price = base
        candles: list[Candle] = []

        for idx in range(limit):
            wave = math.sin(idx / 7.0) * (base * 0.0022)
            noise = rng.uniform(-base * 0.0015, base * 0.0015)
            price = max(1.0, price * (1 + drift) + wave + noise)
            high = price * (1 + rng.uniform(0.0002, 0.003))
            low = price * (1 - rng.uniform(0.0002, 0.003))
            candles.append(Candle(close=round(price, 2), high=round(high, 2), low=round(low, 2)))
        return candles
