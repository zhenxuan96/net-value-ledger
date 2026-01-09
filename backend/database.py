# -*- coding: utf-8 -*-
"""
数据库配置和模型定义
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime

# 数据库配置
SQLALCHEMY_DATABASE_URL = "sqlite:///./ledger.db"

# 创建引擎
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},  # SQLite需要
    echo=False
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 基类
Base = declarative_base()


# ==================== 数据模型 ====================

class Product(Base):
    """产品表"""
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(50), unique=True, nullable=False, index=True, comment="产品代码")
    name = Column(String(200), nullable=False, comment="产品名称")
    type = Column(String(50), default="私募证券投资基金", comment="产品类型")
    issuer = Column(String(200), comment="发行机构")
    establish_date = Column(String(20), comment="成立日期")
    risk_level = Column(String(20), default="中高风险", comment="风险等级")
    management_fee = Column(Float, comment="管理费率(%)")
    custody_fee = Column(Float, comment="托管费率(%)")
    service_fee = Column(Float, comment="服务费率(%)")
    subscription_fee = Column(Float, comment="申购费率(%)")
    redemption_fee = Column(Float, comment="赎回费率(%)")
    fee_type = Column(String(20), default="已扣", comment="费用类型")
    strategy = Column(String(100), comment="投资策略")
    scope = Column(String(200), comment="投资范围")
    info = Column(Text, comment="产品说明")
    remark = Column(Text, comment="备注")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NavData(Base):
    """净值数据表"""
    __tablename__ = "nav_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_code = Column(String(50), nullable=False, index=True, comment="产品代码")
    product_name = Column(String(200), comment="产品名称")
    nav_date = Column(String(20), nullable=False, comment="净值日期")
    unit_nav = Column(Float, nullable=False, comment="单位净值/累计收益")
    accumulated_nav = Column(Float, comment="累计净值")
    daily_change = Column(Float, default=0, comment="日涨跌幅(%)")
    data_type = Column(String(20), default="nav", comment="数据类型: nav=净值型, return=收益型")
    remark = Column(Text, comment="备注")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class Trade(Base):
    """交易记录表"""
    __tablename__ = "trades"

    id = Column(Integer, primary_key=True, autoincrement=True)
    apply_date = Column(String(20), comment="申请日期")
    confirm_date = Column(String(20), nullable=False, comment="确认日期")
    product_code = Column(String(50), nullable=False, index=True, comment="产品代码")
    product_name = Column(String(200), comment="产品名称")
    trade_type = Column(String(20), nullable=False, comment="交易类型")
    amount = Column(Float, nullable=False, comment="交易金额")
    shares = Column(Float, comment="交易份额")
    fee = Column(Float, default=0, comment="交易费用")
    performance_fee = Column(Float, default=0, comment="业绩报酬")
    remark = Column(Text, comment="备注")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class Dividend(Base):
    """分红记录表"""
    __tablename__ = "dividends"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ex_date = Column(String(20), nullable=False, comment="除权日期")
    product_code = Column(String(50), nullable=False, index=True, comment="产品代码")
    product_name = Column(String(200), comment="产品名称")
    per_unit_dividend = Column(Float, nullable=False, comment="每份分红")
    shares = Column(Float, comment="分红份额")
    dividend_amount = Column(Float, comment="分红金额")
    dividend_type = Column(String(20), default="现金分红", comment="分红类型")
    remark = Column(Text, comment="备注")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")


# ==================== 数据库操作 ====================

def get_db() -> Session:
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库（创建所有表）"""
    Base.metadata.create_all(bind=engine)
    print("数据库初始化完成")
