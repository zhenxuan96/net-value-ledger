# -*- coding: utf-8 -*-
"""
文件上传与批量导入API
"""

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import os
import shutil
from datetime import datetime

from database import get_db
from database import Product as ProductModel, NavData as NavDataModel, Trade as TradeModel, Dividend as DividendModel
from schemas import ProductCreate, NavDataCreate, TradeCreate, DividendCreate

router = APIRouter()

# 上传文件保存目录
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/products")
async def import_products(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """导入产品数据"""
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="只支持Excel文件")

    # 保存文件
    file_path = os.path.join(UPLOAD_DIR, f"products_{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 解析Excel
    try:
        import pandas as pd
        df = pd.read_excel(file_path)

        # 预期的列名映射
        column_mapping = {
            '产品代码': 'code',
            '产品名称': 'name',
            '产品类型': 'type',
            '发行机构': 'issuer',
            '成立日期': 'establish_date',
            '风险等级': 'risk_level',
            '管理费率': 'management_fee',
            '托管费率': 'custody_fee',
            '投资策略': 'strategy',
            '备注': 'remark'
        }

        # 重命名列
        df = df.rename(columns=column_mapping)

        success_count = 0
        error_count = 0
        errors = []

        for _, row in df.iterrows():
            try:
                # 检查必填字段
                if pd.isna(row.get('code')) or pd.isna(row.get('name')):
                    errors.append(f"第{_+2}行: 缺少必填字段")
                    error_count += 1
                    continue

                # 检查是否已存在
                existing = db.query(ProductModel).filter(ProductModel.code == row['code']).first()
                if existing:
                    errors.append(f"产品 {row['code']} 已存在，跳过")
                    error_count += 1
                    continue

                # 创建产品
                product = ProductModel(
                    code=str(row['code']),
                    name=str(row['name']),
                    type=str(row.get('type', '私募证券投资基金')),
                    issuer=str(row.get('issuer', '')) if pd.notna(row.get('issuer')) else None,
                    establish_date=str(row.get('establish_date', '')) if pd.notna(row.get('establish_date')) else None,
                    risk_level=str(row.get('risk_level', '中高风险')),
                    management_fee=float(row['management_fee']) if pd.notna(row.get('management_fee')) else None,
                    custody_fee=float(row['custody_fee']) if pd.notna(row.get('custody_fee')) else None,
                    strategy=str(row.get('strategy', '')) if pd.notna(row.get('strategy')) else None,
                    remark=str(row.get('remark', '')) if pd.notna(row.get('remark')) else None
                )
                db.add(product)
                success_count += 1
            except Exception as e:
                errors.append(f"第{_+2}行: {str(e)}")
                error_count += 1

        db.commit()

        return {
            "success": success_count,
            "error": error_count,
            "errors": errors[:10]  # 只返回前10个错误
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件解析失败: {str(e)}")


@router.post("/nav")
async def import_nav(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """导入净值数据"""
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="只支持Excel文件")

    file_path = os.path.join(UPLOAD_DIR, f"nav_{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        import pandas as pd
        df = pd.read_excel(file_path)

        column_mapping = {
            '产品代码': 'product_code',
            '产品名称': 'product_name',
            '净值日期': 'nav_date',
            '单位净值': 'unit_nav',
            '累计净值': 'accumulated_nav',
            '日涨跌幅': 'daily_change',
            '数据类型': 'data_type',
            '备注': 'remark'
        }

        df = df.rename(columns=column_mapping)

        success_count = 0
        error_count = 0
        errors = []

        for _, row in df.iterrows():
            try:
                if pd.isna(row.get('product_code')) or pd.isna(row.get('nav_date')) or pd.isna(row.get('unit_nav')):
                    errors.append(f"第{_+2}行: 缺少必填字段")
                    error_count += 1
                    continue

                nav_data = NavDataModel(
                    product_code=str(row['product_code']),
                    product_name=str(row.get('product_name', '')),
                    nav_date=str(row['nav_date']),
                    unit_nav=float(row['unit_nav']),
                    accumulated_nav=float(row['accumulated_nav']) if pd.notna(row.get('accumulated_nav')) else None,
                    daily_change=float(row['daily_change']) if pd.notna(row.get('daily_change')) else 0,
                    data_type=str(row.get('data_type', 'nav')),
                    remark=str(row.get('remark', '')) if pd.notna(row.get('remark')) else None
                )
                db.add(nav_data)
                success_count += 1
            except Exception as e:
                errors.append(f"第{_+2}行: {str(e)}")
                error_count += 1

        db.commit()

        return {
            "success": success_count,
            "error": error_count,
            "errors": errors[:10]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件解析失败: {str(e)}")


@router.post("/trades")
async def import_trades(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """导入交易记录"""
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="只支持Excel文件")

    file_path = os.path.join(UPLOAD_DIR, f"trades_{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        import pandas as pd
        df = pd.read_excel(file_path)

        column_mapping = {
            '确认日期': 'confirm_date',
            '产品代码': 'product_code',
            '产品名称': 'product_name',
            '交易类型': 'trade_type',
            '交易金额': 'amount',
            '交易份额': 'shares',
            '交易费用': 'fee',
            '业绩报酬': 'performance_fee',
            '备注': 'remark'
        }

        df = df.rename(columns=column_mapping)

        success_count = 0
        error_count = 0
        errors = []

        for _, row in df.iterrows():
            try:
                if pd.isna(row.get('product_code')) or pd.isna(row.get('confirm_date')) or pd.isna(row.get('trade_type')):
                    errors.append(f"第{_+2}行: 缺少必填字段")
                    error_count += 1
                    continue

                trade = TradeModel(
                    confirm_date=str(row['confirm_date']),
                    product_code=str(row['product_code']),
                    product_name=str(row.get('product_name', '')),
                    trade_type=str(row['trade_type']),
                    amount=float(row['amount']),
                    shares=float(row['shares']) if pd.notna(row.get('shares')) else None,
                    fee=float(row['fee']) if pd.notna(row.get('fee')) else 0,
                    performance_fee=float(row['performance_fee']) if pd.notna(row.get('performance_fee')) else 0,
                    remark=str(row.get('remark', '')) if pd.notna(row.get('remark')) else None
                )
                db.add(trade)
                success_count += 1
            except Exception as e:
                errors.append(f"第{_+2}行: {str(e)}")
                error_count += 1

        db.commit()

        return {
            "success": success_count,
            "error": error_count,
            "errors": errors[:10]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件解析失败: {str(e)}")


@router.get("/template/{type}")
async def get_template(type: str):
    """获取导入模板"""
    import pandas as pd
    from fastapi.responses import FileResponse
    from io import BytesIO

    if type == "products":
        df = pd.DataFrame({
            '产品代码': ['EXAMPLE001'],
            '产品名称': ['示例产品'],
            '产品类型': ['私募证券投资基金'],
            '发行机构': ['示例机构'],
            '成立日期': ['2024-01-01'],
            '风险等级': ['中高风险'],
            '管理费率': [1.5],
            '托管费率': [0.25],
            '投资策略': ['价值投资'],
            '备注': ['']
        })
    elif type == "nav":
        df = pd.DataFrame({
            '产品代码': ['EXAMPLE001'],
            '产品名称': ['示例产品'],
            '净值日期': ['2024-01-01'],
            '单位净值': [1.0000],
            '累计净值': [1.0000],
            '日涨跌幅': [0],
            '数据类型': ['nav'],
            '备注': ['']
        })
    elif type == "trades":
        df = pd.DataFrame({
            '确认日期': ['2024-01-01'],
            '产品代码': ['EXAMPLE001'],
            '产品名称': ['示例产品'],
            '交易类型': ['买入'],
            '交易金额': [100000],
            '交易份额': [100000],
            '交易费用': [0],
            '业绩报酬': [0],
            '备注': ['']
        })
    else:
        raise HTTPException(status_code=404, detail="模板类型不存在")

    # 生成Excel文件
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='导入数据')
    output.seek(0)

    # 保存到临时文件
    template_path = os.path.join(UPLOAD_DIR, f"template_{type}.xlsx")
    with open(template_path, "wb") as f:
        f.write(output.read())

    return FileResponse(
        template_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=f"{type}_template.xlsx"
    )
