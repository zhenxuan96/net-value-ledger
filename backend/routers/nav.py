# -*- coding: utf-8 -*-
from __future__ import division
"""
净值数据API
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from database import get_db
from database import NavData as NavDataModel, Product as ProductModel, Trade as TradeModel
from schemas import NavDataCreate, NavData

router = APIRouter()


@router.get("/product/{product_code}/cost")
async def get_product_cost(product_code: str, db: Session = Depends(get_db)):
    """获取产品的投资成本（用于收益型产品计算收益率）"""
    buy_amount = db.query(func.sum(TradeModel.amount)).filter(
        TradeModel.product_code == product_code,
        TradeModel.trade_type == "买入"
    ).scalar() or 0

    sell_amount = db.query(func.sum(TradeModel.amount)).filter(
        TradeModel.product_code == product_code,
        TradeModel.trade_type == "卖出"
    ).scalar() or 0

    cost = buy_amount - sell_amount
    return {"product_code": product_code, "cost": cost}


@router.get("/product/{product_code}", response_model=List[NavData])
async def get_product_nav(product_code: str, db: Session = Depends(get_db)):
    """获取指定产品的净值数据"""
    nav_data = db.query(NavDataModel).filter(
        NavDataModel.product_code == product_code
    ).order_by(NavDataModel.nav_date.desc()).all()
    return nav_data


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


@router.post("/", response_model=NavData)
async def create_nav(nav: NavDataCreate, db: Session = Depends(get_db)):
    """添加净值数据"""
    product = db.query(ProductModel).filter(ProductModel.code == nav.product_code).first()
    if not product:
        raise HTTPException(status_code=404, detail="产品不存在")

    if nav.data_type == "return":
        cost = _get_product_cost(nav.product_code, db)

        if cost > 0:
            return_rate = float(nav.unit_nav) / float(cost)
            nav_data_dict = nav.model_dump()
            nav_data_dict["unit_nav"] = 1.0 + return_rate
            db_nav = NavDataModel(**nav_data_dict)
        else:
            db_nav = NavDataModel(**nav.model_dump())
    else:
        db_nav = NavDataModel(**nav.model_dump())

    db.add(db_nav)
    db.commit()
    db.refresh(db_nav)
    return db_nav


@router.delete("/{nav_id}")
async def delete_nav(nav_id: int, db: Session = Depends(get_db)):
    """删除净值数据"""
    db_nav = db.query(NavDataModel).filter(NavDataModel.id == nav_id).first()
    if not db_nav:
        raise HTTPException(status_code=404, detail="净值数据不存在")

    db.delete(db_nav)
    db.commit()
    return {"message": "删除成功"}
