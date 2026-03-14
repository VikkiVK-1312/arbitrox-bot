from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.bot import BotInstance
from app.models.trade import Trade
from app.models.user import User

router = APIRouter()


@router.get('')
def get_dashboard(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    bots = db.query(BotInstance).filter(BotInstance.user_id == current_user.id).all()
    bot_ids = [b.id for b in bots]
    trade_count = 0
    total_pnl = 0.0
    recent_trades = []

    if bot_ids:
        trade_count = db.query(Trade).filter(Trade.bot_id.in_(bot_ids)).count()
        total_pnl = (
            db.query(func.coalesce(func.sum(Trade.pnl), 0.0))
            .filter(Trade.bot_id.in_(bot_ids))
            .scalar()
        )
        recent_trades = (
            db.query(Trade)
            .filter(Trade.bot_id.in_(bot_ids))
            .order_by(Trade.created_at.desc())
            .limit(10)
            .all()
        )

    return {
        "bot_count": len(bots),
        "active_bots": len([b for b in bots if b.is_active]),
        "trade_count": trade_count,
        "total_pnl": round(float(total_pnl or 0.0), 2),
        "bots": [
            {
                "id": b.id,
                "name": b.name,
                "strategy": b.strategy,
                "symbol": b.symbol,
                "timeframe": b.timeframe,
                "is_active": b.is_active,
                "last_signal": b.last_signal,
                "paper_balance": b.paper_balance,
            }
            for b in bots
        ],
        "recent_trades": [
            {
                "id": t.id,
                "symbol": t.symbol,
                "side": t.side,
                "strategy": t.strategy,
                "entry_price": t.entry_price,
                "exit_price": t.exit_price,
                "quantity": t.quantity,
                "pnl": t.pnl,
                "status": t.status,
            }
            for t in recent_trades
        ],
    }
