# -*- coding: utf-8 -*-
"""
产品管理API
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from database import Product as ProductModel
from schemas import ProductCreate, ProductUpdate, Product

router = APIRouter()


@router.get("/", response_model=List[Product])
async def get_products(db: Session = Depends(get_db)):
    """获取所有产品"""
    products = db.query(ProductModel).order_by(ProductModel.code).all()
    return products


@router.get("/{code}", response_model=Product)
async def get_product(code: str, db: Session = Depends(get_db)):
    """获取单个产品"""
    product = db.query(ProductModel).filter(ProductModel.code == code).first()
    if not product:
        raise HTTPException(status_code=404, detail="产品不存在")
    return product


@router.post("/", response_model=Product)
async def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    """创建产品"""
    # 检查代码是否已存在
    existing = db.query(ProductModel).filter(ProductModel.code == product.code).first()
    if existing:
        raise HTTPException(status_code=400, detail="产品代码已存在")

    db_product = ProductModel(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@router.put("/{code}", response_model=Product)
async def update_product(code: str, product: ProductUpdate, db: Session = Depends(get_db)):
    """更新产品"""
    db_product = db.query(ProductModel).filter(ProductModel.code == code).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="产品不存在")

    for key, value in product.model_dump(exclude_unset=True).items():
        setattr(db_product, key, value)

    db.commit()
    db.refresh(db_product)
    return db_product


@router.delete("/{code}")
async def delete_product(code: str, db: Session = Depends(get_db)):
    """删除产品"""
    db_product = db.query(ProductModel).filter(ProductModel.code == code).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="产品不存在")

    db.delete(db_product)
    db.commit()
    return {"message": "删除成功"}
