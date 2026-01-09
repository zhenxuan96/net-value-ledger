# -*- coding: utf-8 -*-
"""
持仓汇总API
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from database import get_db
from database import Trade as TradeModel, NavData as NavDataModel, Dividend as DividendModel
from schemas import HoldingSummary

router = APIRouter()


def _get_product_cost(product_code: str, db: Session) -> float:
    """获取产品投资成本的内部函数"""
    buy_amount = db.query(func.sum(TradeModel.amount)).filter(
        TradeModel.product_code == product_code,
        TradeModel.trade_type == "买入"
    ).scalar() or 0

    sell_amount = db.query(func.sum(TradeModel.amount)).filter(
        TradeModel.product_code == product_code,
        TradeModel.trade_type == "卖出"
    ).scalar() or 0

    return buy_amount - sell_amount


@router.get("/", response_model=List[HoldingSummary])
async def get_holdings(db: Session = Depends(get_db)):
    """获取持仓汇总"""
    # 获取所有交易记录，按产品分组
    trades = db.query(TradeModel).all()

    holdings_dict = {}

    for trade in trades:
        code = trade.product_code
        name = trade.product_name

        if code not in holdings_dict:
            holdings_dict[code] = {
                "product_code": code,
                "product_name": name,
                "shares": 0,
                "cost": 0,
                "total_fee": 0
            }

        h = holdings_dict[code]
        if trade.trade_type == "买入":
            h["shares"] += trade.shares or 0
            h["cost"] += trade.amount
            h["total_fee"] += (trade.fee or 0) + (trade.performance_fee or 0)
        elif trade.trade_type == "卖出":
            h["shares"] -= trade.shares or 0
            h["cost"] -= trade.amount
            h["total_fee"] += (trade.fee or 0) + (trade.performance_fee or 0)

    # 获取累计分红和最新净值
    result = []
    for code, h in holdings_dict.items():
        if h["shares"] <= 0:
            continue

        # 获取最新净值
        latest_nav = db.query(NavDataModel).filter(
            NavDataModel.product_code == code
        ).order_by(NavDataModel.nav_date.desc()).first()

        # 判断产品类型：净值型还是收益型
        is_return_type = latest_nav and latest_nav.data_type == "return"

        if is_return_type:
            # 收益型产品（如美元债）
            # unit_nav 存储的是 1 + 收益率（类似净值格式）
            # 累计收益 = (unit_nav - 1) * 成本
            # 市值 = 成本 + 累计收益
            nav_value = latest_nav.unit_nav if latest_nav else 1.0
            cumulative_return = (nav_value - 1) * h["cost"]  # 累计收益金额
            unit_nav = None  # 收益型产品不显示单位净值
            market_value = h["cost"] + cumulative_return
            accumulated_dividend = 0  # 收益型产品不计算分红
        else:
            # 净值型产品（如基金）
            unit_nav = latest_nav.unit_nav if latest_nav else None
            market_value = h["shares"] * unit_nav if unit_nav else 0

            # 获取累计分红
            dividends = db.query(DividendModel).filter(
                DividendModel.product_code == code
            ).all()
            accumulated_dividend = sum(d.dividend_amount or 0 for d in dividends)

        # 计算总收益
        if is_return_type:
            # 收益型：总收益 = 累计收益 - 总费用
            nav_value = latest_nav.unit_nav if latest_nav else 1.0
            cumulative_return = (nav_value - 1) * h["cost"]
            total_return = cumulative_return - h["total_fee"]
        else:
            # 净值型：总收益 = 市值 - 成本 + 分红 - 费用
            total_return = market_value - h["cost"] + accumulated_dividend - h["total_fee"]

        return_rate = (total_return / h["cost"] * 100) if h["cost"] > 0 else 0

        result.append(HoldingSummary(
            product_code=code,
            product_name=h["product_name"],
            shares=round(h["shares"], 4),
            cost=round(h["cost"], 2),
            unit_nav=round(unit_nav, 4) if unit_nav else None,
            market_value=round(market_value, 2),
            accumulated_dividend=round(accumulated_dividend, 2),
            total_fee=round(h["total_fee"], 2),
            total_return=round(total_return, 2),
            return_rate=round(return_rate, 2)
        ))

    return result


@router.get("/stats")
async def get_holdings_stats(db: Session = Depends(get_db)):
    """获取持仓统计"""
    holdings = await get_holdings(db)

    total_market_value = sum(h.market_value or 0 for h in holdings)
    total_cost = sum(h.cost for h in holdings)
    total_return = sum(h.total_return for h in holdings)

    return {
        "total_market_value": round(total_market_value, 2),
        "total_cost": round(total_cost, 2),
        "total_return": round(total_return, 2),
        "return_rate": round((total_return / total_cost * 100) if total_cost > 0 else 0, 2),
        "product_count": len(holdings)
    }
