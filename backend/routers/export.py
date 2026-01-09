# -*- coding: utf-8 -*-
"""
数据导出API
"""

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io
import pandas as pd
from datetime import datetime
from urllib.parse import quote

from database import get_db
from database import Product, NavData, Trade, Dividend

router = APIRouter()


def generate_excel(data, columns, filename_prefix):
    """生成Excel文件"""
    df = pd.DataFrame(data)
    if columns:
        df = df[columns]

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Sheet1')
    output.seek(0)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{filename_prefix}_{timestamp}.xlsx"

    return output, filename


@router.get("/products")
async def export_products(db: Session = Depends(get_db)):
    """导出产品列表"""
    products = db.query(Product).order_by(Product.code).all()

    data = [{
        '产品代码': p.code,
        '产品名称': p.name,
        '产品类型': p.type,
        '发行机构': p.issuer or '',
        '成立日期': p.establish_date or '',
        '风险等级': p.risk_level,
        '管理费率': p.management_fee or '',
        '托管费率': p.custody_fee or '',
        '投资策略': p.strategy or '',
        '备注': p.remark or ''
    } for p in products]

    output, filename = generate_excel(data, None, 'products')

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}"}
    )


@router.get("/nav")
async def export_nav(db: Session = Depends(get_db)):
    """导出净值数据"""
    nav_data = db.query(NavData).order_by(
        NavData.product_code, NavData.nav_date.desc()
    ).all()

    data = [{
        '产品代码': n.product_code,
        '产品名称': n.product_name,
        '净值日期': n.nav_date,
        '单位净值': n.unit_nav,
        '累计净值': n.accumulated_nav or '',
        '日涨跌幅': n.daily_change or '',
        '备注': n.remark or ''
    } for n in nav_data]

    output, filename = generate_excel(data, None, 'nav_data')

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}"}
    )


@router.get("/trades")
async def export_trades(db: Session = Depends(get_db)):
    """导出交易记录"""
    trades = db.query(Trade).order_by(Trade.confirm_date.desc()).all()

    data = [{
        '申请日期': t.apply_date or '',
        '确认日期': t.confirm_date,
        '产品代码': t.product_code,
        '产品名称': t.product_name,
        '交易类型': t.trade_type,
        '交易金额': t.amount,
        '交易份额': t.shares,
        '交易费用': t.fee,
        '业绩报酬': t.performance_fee,
        '备注': t.remark or ''
    } for t in trades]

    output, filename = generate_excel(data, None, 'trades')

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}"}
    )


@router.get("/holdings")
async def export_holdings(db: Session = Depends(get_db)):
    """导出持仓汇总"""
    from routers.holdings import get_holdings
    holdings = await get_holdings(db)

    data = [{
        '产品代码': h.product_code,
        '产品名称': h.product_name,
        '持有份额': h.shares,
        '持有成本': h.cost,
        '单位净值': h.unit_nav or '',
        '当前市值': h.market_value or '',
        '累计分红': h.accumulated_dividend,
        '累计费用': h.total_fee,
        '总收益': h.total_return,
        '收益率': f"{h.return_rate}%"
    } for h in holdings]

    output, filename = generate_excel(data, None, 'holdings')

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}"}
    )
