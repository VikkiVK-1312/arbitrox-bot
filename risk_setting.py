from sqlalchemy import Column, Float, ForeignKey, Integer
from sqlalchemy.orm import relationship

from app.db.session import Base


class RiskSetting(Base):
    __tablename__ = "risk_settings"

    id = Column(Integer, primary_key=True, index=True)
    bot_id = Column(Integer, ForeignKey("bot_instances.id"), unique=True, nullable=False)
    risk_per_trade_pct = Column(Float, default=1.0)
    stop_loss_pct = Column(Float, default=2.0)
    take_profit_pct = Column(Float, default=4.0)
    max_daily_loss_pct = Column(Float, default=5.0)
    max_open_positions = Column(Integer, default=1)

    bot = relationship("BotInstance", back_populates="risk_settings")
