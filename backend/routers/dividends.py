# -*- coding: utf-8 -*-
"""
分红记录API
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from database import Dividend as DividendModel, Product as ProductModel
from schemas import DividendCreate, Dividend

router = APIRouter()


@router.get("/", response_model=List[Dividend])
async def get_dividends(db: Session = Depends(get_db)):
    """获取所有分红记录"""
    dividends = db.query(DividendModel).order_by(DividendModel.ex_date.desc()).all()
    return dividends


@router.get("/product/{product_code}", response_model=List[Dividend])
async def get_product_dividends(product_code: str, db: Session = Depends(get_db)):
    """获取指定产品的分红记录"""
    dividends = db.query(DividendModel).filter(
        DividendModel.product_code == product_code
    ).order_by(DividendModel.ex_date.desc()).all()
    return dividends


@router.post("/", response_model=Dividend)
async def create_dividend(dividend: DividendCreate, db: Session = Depends(get_db)):
    """添加分红记录"""
    # 验证产品是否存在
    product = db.query(ProductModel).filter(ProductModel.code == dividend.product_code).first()
    if not product:
        raise HTTPException(status_code=404, detail="产品不存在")

    db_dividend = DividendModel(**dividend.model_dump())
    db.add(db_dividend)
    db.commit()
    db.refresh(db_dividend)
    return db_dividend


@router.delete("/{dividend_id}")
async def delete_dividend(dividend_id: int, db: Session = Depends(get_db)):
    """删除分红记录"""
    db_dividend = db.query(DividendModel).filter(DividendModel.id == dividend_id).first()
    if not db_dividend:
        raise HTTPException(status_code=404, detail="分红记录不存在")

    db.delete(db_dividend)
    db.commit()
    return {"message": "删除成功"}
