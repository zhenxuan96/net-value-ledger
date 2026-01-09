# -*- coding: utf-8 -*-
"""
风险管理API
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from database import get_db
from database import NavData as NavDataModel, Product
from schemas import DashboardStats

router = APIRouter()


@router.get("/metrics")
async def get_risk_metrics(db: Session = Depends(get_db)):
    """获取所有产品的风险指标"""
    products = db.query(Product).all()
    result = []

    for product in products:
        nav_data = db.query(NavDataModel).filter(
            NavDataModel.product_code == product.code,
            NavDataModel.data_type == "nav"  # 只计算净值型产品
        ).order_by(NavDataModel.nav_date).all()

        if not nav_data or len(nav_data) < 2:
            continue

        nav_values = [n.unit_nav for n in nav_data]

        # 计算最大回撤
        max_drawdown = calculate_max_drawdown(nav_values)

        # 计算波动率（年化）
        volatility = calculate_volatility(nav_values)

        # 计算夏普比率（假设无风险利率为3%）
        sharpe_ratio = calculate_sharpe_ratio(nav_values, risk_free_rate=0.03)

        result.append({
            "product_code": product.code,
            "product_name": product.name,
            "max_drawdown": round(max_drawdown, 4),
            "volatility": round(volatility, 4),
            "sharpe_ratio": round(sharpe_ratio, 4),
            "current_nav": round(nav_values[-1], 4),
            "nav_count": len(nav_values)
        })

    return result


@router.get("/alerts")
async def get_risk_alerts(db: Session = Depends(get_db)):
    """获取风险预警"""
    from routers.holdings import get_holdings, _get_product_cost

    products = db.query(Product).all()
    alerts = []

    for product in products:
        # 获取最新净值
        latest_nav = db.query(NavDataModel).filter(
            NavDataModel.product_code == product.code
        ).order_by(NavDataModel.nav_date.desc()).first()

        if not latest_nav:
            continue

        # 检查净值更新频率（超过30天未更新）
        from datetime import datetime, timedelta
        if latest_nav.nav_date:
            try:
                last_date = datetime.strptime(latest_nav.nav_date, "%Y-%m-%d")
                days_since_update = (datetime.now() - last_date).days
                if days_since_update > 30:
                    alerts.append({
                        "type": "warning",
                        "level": "medium",
                        "product_code": product.code,
                        "product_name": product.name,
                        "message": f"已{days_since_update}天未更新净值数据"
                    })
            except:
                pass

        # 检查收益型产品亏损情况
        if latest_nav.data_type == "return" and latest_nav.unit_nav < 1.0:
            cost = _get_product_cost(product.code, db)
            if cost > 0:
                return_rate = (latest_nav.unit_nav - 1.0) * 100
                alerts.append({
                    "type": "loss",
                    "level": "high" if return_rate < -5 else "medium",
                    "product_code": product.code,
                    "product_name": product.name,
                    "message": f"累计亏损{return_rate:.2f}%"
                })

        # 检查净值型产品回撤
        if latest_nav.data_type == "nav":
            nav_data = db.query(NavDataModel).filter(
                NavDataModel.product_code == product.code,
                NavDataModel.data_type == "nav"
            ).order_by(NavDataModel.nav_date).limit(100).all()

            if len(nav_data) >= 2:
                nav_values = [n.unit_nav for n in nav_data]
                max_dd = calculate_max_drawdown(nav_values)
                if max_dd < -0.10:  # 回撤超过10%
                    alerts.append({
                        "type": "drawdown",
                        "level": "high" if max_dd < -0.20 else "medium",
                        "product_code": product.code,
                        "product_name": product.name,
                        "message": f"最大回撤{max_dd*100:.2f}%"
                    })

    return alerts


def calculate_max_drawdown(nav_values):
    """计算最大回撤"""
    if not nav_values or len(nav_values) < 2:
        return 0

    max_drawdown = 0
    peak = nav_values[0]

    for value in nav_values:
        if value > peak:
            peak = value
        drawdown = (value - peak) / peak if peak > 0 else 0
        if drawdown < max_drawdown:
            max_drawdown = drawdown

    return max_drawdown


def calculate_volatility(nav_values, annualize=True):
    """计算波动率"""
    if len(nav_values) < 2:
        return 0

    # 计算日收益率
    returns = []
    for i in range(1, len(nav_values)):
        if nav_values[i-1] > 0:
            ret = (nav_values[i] - nav_values[i-1]) / nav_values[i-1]
            returns.append(ret)

    if not returns:
        return 0

    # 计算标准差
    import statistics
    volatility = statistics.stdev(returns) if len(returns) > 1 else 0

    # 年化（假设252个交易日）
    if annualize:
        volatility = volatility * (252 ** 0.5)

    return volatility


def calculate_sharpe_ratio(nav_values, risk_free_rate=0.03):
    """计算夏普比率"""
    if len(nav_values) < 2:
        return 0

    # 计算日收益率
    returns = []
    for i in range(1, len(nav_values)):
        if nav_values[i-1] > 0:
            ret = (nav_values[i] - nav_values[i-1]) / nav_values[i-1]
            returns.append(ret)

    if not returns:
        return 0

    import statistics
    avg_return = statistics.mean(returns)
    volatility = statistics.stdev(returns) if len(returns) > 1 else 0

    if volatility == 0:
        return 0

    # 年化
    avg_return_annual = avg_return * 252
    volatility_annual = volatility * (252 ** 0.5)

    # 夏普比率 = (年化收益 - 无风险利率) / 年化波动率
    sharpe = (avg_return_annual - risk_free_rate) / volatility_annual

    return sharpe
