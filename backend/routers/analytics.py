# -*- coding: utf-8 -*-
"""
数据分析API
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from database import get_db
from database import Product, NavData, Trade, Dividend
from schemas import DashboardStats, ProductPerformance, NavTrend

router = APIRouter()


@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(db: Session = Depends(get_db)):
    """获取仪表盘统计数据"""
    product_count = db.query(func.count(Product.id)).scalar() or 0
    nav_count = db.query(func.count(NavData.id)).scalar() or 0
    trade_count = db.query(func.count(Trade.id)).scalar() or 0
    dividend_count = db.query(func.count(Dividend.id)).scalar() or 0

    # 计算持仓汇总
    from routers.holdings import get_holdings
    holdings = await get_holdings(db)

    total_market_value = sum(h.market_value or 0 for h in holdings)
    total_cost = sum(h.cost for h in holdings)
    total_return = sum(h.total_return for h in holdings)
    total_return_rate = (total_return / total_cost * 100) if total_cost > 0 else 0

    return DashboardStats(
        product_count=product_count,
        nav_count=nav_count,
        trade_count=trade_count,
        dividend_count=dividend_count,
        total_market_value=round(total_market_value, 2),
        total_cost=round(total_cost, 2),
        total_return=round(total_return, 2),
        total_return_rate=round(total_return_rate, 2)
    )


@router.get("/performance", response_model=List[ProductPerformance])
async def get_products_performance(db: Session = Depends(get_db)):
    """获取各产品表现分析"""
    products = db.query(Product).all()

    result = []
    for product in products:
        nav_data = db.query(NavData).filter(
            NavData.product_code == product.code
        ).order_by(NavData.nav_date).all()

        if not nav_data:
            result.append(ProductPerformance(
                product_code=product.code,
                product_name=product.name,
                nav_count=0
            ))
            continue

        latest = nav_data[-1]
        nav_values = [n.unit_nav for n in nav_data]

        result.append(ProductPerformance(
            product_code=product.code,
            product_name=product.name,
            nav_count=len(nav_data),
            latest_nav=latest.unit_nav,
            latest_nav_date=latest.nav_date,
            ytd_return=round((latest.unit_nav - nav_values[0]) / nav_values[0] * 100, 2) if nav_values[0] > 0 else 0,
            max_nav=round(max(nav_values), 4),
            min_nav=round(min(nav_values), 4),
            avg_nav=round(sum(nav_values) / len(nav_values), 4)
        ))

    return result


@router.get("/nav-trend", response_model=NavTrend)
async def get_nav_trend(db: Session = Depends(get_db)):
    """获取净值趋势数据"""
    products = db.query(Product).all()

    dates_set = set()
    series = []

    for product in products:
        nav_data = db.query(NavData).filter(
            NavData.product_code == product.code
        ).order_by(NavData.nav_date).all()

        if nav_data:
            data = [{"date": n.nav_date, "value": n.unit_nav} for n in nav_data]
            dates_set.update([n.nav_date for n in nav_data])
            series.append({
                "name": product.name,
                "code": product.code,
                "data": data
            })

    dates = sorted(list(dates_set))

    return NavTrend(
        dates=dates,
        series=series
    )


@router.get("/return-ranking")
async def get_return_ranking(db: Session = Depends(get_db)):
    """获取收益排行榜"""
    from routers.holdings import get_holdings
    holdings = await get_holdings(db)

    ranking = sorted(holdings, key=lambda h: h.return_rate or 0, reverse=True)

    return [
        {
            "rank": i + 1,
            "product_code": h.product_code,
            "product_name": h.product_name,
            "return_rate": h.return_rate,
            "total_return": h.total_return
        }
        for i, h in enumerate(ranking)
    ]
