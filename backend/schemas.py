# -*- coding: utf-8 -*-
"""
Pydantic数据模型
用于API请求和响应的数据验证
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ==================== 产品相关 ====================

class ProductBase(BaseModel):
    """产品基础模型"""
    code: str = Field(..., description="产品代码")
    name: str = Field(..., description="产品名称")
    type: Optional[str] = "私募证券投资基金"
    issuer: Optional[str] = None
    establish_date: Optional[str] = None
    risk_level: Optional[str] = "中高风险"
    management_fee: Optional[float] = None
    custody_fee: Optional[float] = None
    service_fee: Optional[float] = None
    subscription_fee: Optional[float] = None
    redemption_fee: Optional[float] = None
    fee_type: Optional[str] = "已扣"
    strategy: Optional[str] = None
    scope: Optional[str] = None
    info: Optional[str] = None
    remark: Optional[str] = None


class ProductCreate(ProductBase):
    """创建产品请求"""
    pass


class ProductUpdate(ProductBase):
    """更新产品请求"""
    pass


class Product(ProductBase):
    """产品响应"""
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ==================== 净值相关 ====================

class NavDataBase(BaseModel):
    """净值数据基础模型"""
    product_code: str
    product_name: str
    nav_date: str
    unit_nav: float
    accumulated_nav: Optional[float] = None
    daily_change: Optional[float] = 0
    data_type: Optional[str] = "nav"  # nav=净值型, return=收益型
    remark: Optional[str] = None


class NavDataCreate(NavDataBase):
    """创建净值数据请求"""
    pass


class NavData(NavDataBase):
    """净值数据响应"""
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ==================== 交易相关 ====================

class TradeBase(BaseModel):
    """交易记录基础模型"""
    trade_date: Optional[str] = None  # 旧数据库可能没有此字段
    confirm_date: str
    product_code: str
    product_name: str
    trade_type: str
    amount: float
    shares: float
    fee: float = 0
    performance_fee: float = 0
    remark: Optional[str] = None


class TradeCreate(TradeBase):
    """创建交易记录请求"""
    pass


class Trade(TradeBase):
    """交易记录响应"""
    id: int
    apply_date: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ==================== 分红相关 ====================

class DividendBase(BaseModel):
    """分红记录基础模型"""
    ex_date: str
    product_code: str
    product_name: str
    per_unit_dividend: float
    shares: float
    dividend_amount: float
    dividend_type: str = "现金分红"
    remark: Optional[str] = None


class DividendCreate(DividendBase):
    """创建分红记录请求"""
    pass


class Dividend(DividendBase):
    """分红记录响应"""
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ==================== 持仓相关 ====================

class HoldingSummary(BaseModel):
    """持仓汇总"""
    product_code: str
    product_name: str
    shares: float
    cost: float
    unit_nav: Optional[float] = None
    market_value: Optional[float] = None
    accumulated_dividend: float = 0
    total_fee: float = 0
    total_return: float = 0
    return_rate: float = 0


# ==================== 仪表盘相关 ====================

class DashboardStats(BaseModel):
    """仪表盘统计数据"""
    product_count: int
    nav_count: int
    trade_count: int
    dividend_count: int
    total_market_value: float
    total_cost: float
    total_return: float
    total_return_rate: float


# ==================== 数据分析相关 ====================

class ProductPerformance(BaseModel):
    """产品表现分析"""
    product_code: str
    product_name: str
    nav_count: int
    latest_nav: Optional[float] = None
    latest_nav_date: Optional[str] = None
    ytd_return: Optional[float] = None
    max_nav: Optional[float] = None
    min_nav: Optional[float] = None
    avg_nav: Optional[float] = None


class NavTrend(BaseModel):
    """净值趋势数据"""
    dates: list[str]
    series: list[dict]  # [{name: "产品名", data: [1.0, 1.1, ...]}]


class PortfolioDistribution(BaseModel):
    """投资组合分布"""
    by_product: list[dict]  # [{name: "产品名", value: 金额}]
    by_type: list[dict]
    by_strategy: list[dict]
