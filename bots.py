from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.bot import BotInstance
from app.models.risk_setting import RiskSetting
from app.models.trade import Trade
from app.models.user import User
from app.schemas.bot import BotCreate, BotUpdate, RiskSettingsCreate
from app.services.paper_trading import PaperTradingService

router = APIRouter()


def serialize_bot(bot: BotInstance) -> dict:
    risk = bot.risk_settings
    return {
        "id": bot.id,
        "name": bot.name,
        "strategy": bot.strategy,
        "symbol": bot.symbol,
        "timeframe": bot.timeframe,
        "paper_exchange": bot.paper_exchange,
        "is_active": bot.is_active,
        "last_signal": bot.last_signal,
        "paper_balance": bot.paper_balance,
        "risk_settings": {
            "risk_per_trade_pct": risk.risk_per_trade_pct if risk else 1.0,
            "stop_loss_pct": risk.stop_loss_pct if risk else 2.0,
            "take_profit_pct": risk.take_profit_pct if risk else 4.0,
            "max_daily_loss_pct": risk.max_daily_loss_pct if risk else 5.0,
            "max_open_positions": risk.max_open_positions if risk else 1,
        },
    }


@router.get('')
def list_bots(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    bots = db.query(BotInstance).filter(BotInstance.user_id == current_user.id).all()
    return [serialize_bot(bot) for bot in bots]


@router.post('')
def create_bot(
    payload: BotCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bot = BotInstance(
        user_id=current_user.id,
        name=payload.name,
        strategy=payload.strategy,
        symbol=payload.symbol.upper(),
        timeframe=payload.timeframe,
        is_active=False,
    )
    db.add(bot)
    db.commit()
    db.refresh(bot)

    risk = RiskSetting(bot_id=bot.id)
    db.add(risk)
    db.commit()
    db.refresh(risk)
    db.refresh(bot)
    return serialize_bot(bot)


@router.put('/{bot_id}')
def update_bot(
    bot_id: int,
    payload: BotUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bot = db.query(BotInstance).filter(
        BotInstance.id == bot_id, BotInstance.user_id == current_user.id
    ).first()
    if not bot:
        raise HTTPException(status_code=404, detail='Bot not found')

    for field, value in payload.model_dump(exclude_none=True).items():
        if field == 'symbol' and value:
            value = value.upper()
        setattr(bot, field, value)

    db.add(bot)
    db.commit()
    db.refresh(bot)
    return serialize_bot(bot)


@router.delete('/{bot_id}')
def delete_bot(
    bot_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bot = db.query(BotInstance).filter(
        BotInstance.id == bot_id, BotInstance.user_id == current_user.id
    ).first()
    if not bot:
        raise HTTPException(status_code=404, detail='Bot not found')

    db.query(Trade).filter(Trade.bot_id == bot.id).delete()
    db.query(RiskSetting).filter(RiskSetting.bot_id == bot.id).delete()
    db.delete(bot)
    db.commit()
    return {"deleted": True, "bot_id": bot_id}


@router.put('/{bot_id}/risk')
def update_risk_settings(
    bot_id: int,
    payload: RiskSettingsCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bot = db.query(BotInstance).filter(
        BotInstance.id == bot_id, BotInstance.user_id == current_user.id
    ).first()
    if not bot:
        raise HTTPException(status_code=404, detail='Bot not found')

    risk = db.query(RiskSetting).filter(RiskSetting.bot_id == bot.id).first()
    if not risk:
        risk = RiskSetting(bot_id=bot.id)
        db.add(risk)

    for field, value in payload.model_dump().items():
        setattr(risk, field, value)

    db.commit()
    db.refresh(risk)
    db.refresh(bot)
    return serialize_bot(bot)


@router.post('/{bot_id}/toggle')
def toggle_bot(
    bot_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bot = db.query(BotInstance).filter(
        BotInstance.id == bot_id, BotInstance.user_id == current_user.id
    ).first()
    if not bot:
        raise HTTPException(status_code=404, detail='Bot not found')

    bot.is_active = not bot.is_active
    db.add(bot)
    db.commit()
    db.refresh(bot)
    return serialize_bot(bot)


@router.post('/{bot_id}/run')
def run_bot_once(
    bot_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bot = db.query(BotInstance).filter(
        BotInstance.id == bot_id, BotInstance.user_id == current_user.id
    ).first()
    if not bot:
        raise HTTPException(status_code=404, detail='Bot not found')
    return PaperTradingService.run_cycle(db, bot)
