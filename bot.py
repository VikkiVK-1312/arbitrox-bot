from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import relationship

from app.db.session import Base


class BotInstance(Base):
    __tablename__ = "bot_instances"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    strategy = Column(String, nullable=False)
    symbol = Column(String, nullable=False)
    timeframe = Column(String, default="15m", nullable=False)
    paper_exchange = Column(String, default="binance_paper", nullable=False)
    is_active = Column(Boolean, default=False)
    last_signal = Column(String, default="HOLD")
    paper_balance = Column(Float, default=10000.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="bots")
    risk_settings = relationship("RiskSetting", back_populates="bot", uselist=False)
    trades = relationship("Trade", back_populates="bot")
