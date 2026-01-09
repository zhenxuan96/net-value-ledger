# -*- coding: utf-8 -*-
"""
交易记录API
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from database import Trade as TradeModel, Product as ProductModel
from schemas import TradeCreate, Trade

router = APIRouter()


@router.get("/", response_model=List[Trade])
async def get_trades(db: Session = Depends(get_db)):
    """获取所有交易记录"""
    trades = db.query(TradeModel).order_by(TradeModel.confirm_date.desc()).all()
    return trades


@router.get("/product/{product_code}", response_model=List[Trade])
async def get_product_trades(product_code: str, db: Session = Depends(get_db)):
    """获取指定产品的交易记录"""
    trades = db.query(TradeModel).filter(
        TradeModel.product_code == product_code
    ).order_by(TradeModel.confirm_date.desc()).all()
    return trades


@router.post("/", response_model=Trade)
async def create_trade(trade: TradeCreate, db: Session = Depends(get_db)):
    """创建交易记录"""
    # 验证产品是否存在
    product = db.query(ProductModel).filter(ProductModel.code == trade.product_code).first()
    if not product:
        raise HTTPException(status_code=404, detail="产品不存在")

    db_trade = TradeModel(
        apply_date=trade.trade_date,
        **trade.model_dump()
    )
    db.add(db_trade)
    db.commit()
    db.refresh(db_trade)
    return db_trade


@router.delete("/{trade_id}")
async def delete_trade(trade_id: int, db: Session = Depends(get_db)):
    """删除交易记录"""
    db_trade = db.query(TradeModel).filter(TradeModel.id == trade_id).first()
    if not db_trade:
        raise HTTPException(status_code=404, detail="交易记录不存在")

    db.delete(db_trade)
    db.commit()
    return {"message": "删除成功"}
