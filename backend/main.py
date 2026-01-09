# -*- coding: utf-8 -*-
"""
净值产品台账管理系统 v2.0 - 后端API
FastAPI + SQLAlchemy + SQLite
"""

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

# 导入路由
from routers import products, trades, nav, dividends, holdings, analytics, export, risk, upload

# 数据库初始化
from database import init_db


# 创建应用
app = FastAPI(
    title="净值产品台账管理系统 API",
    version="2.0.0",
    description="净值产品台账管理系统的RESTful API"
)


# 启动事件
@app.on_event("startup")
async def startup_event():
    """应用启动时初始化数据库"""
    init_db()

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(products.router, prefix="/api/products", tags=["产品管理"])
app.include_router(trades.router, prefix="/api/trades", tags=["交易记录"])
app.include_router(nav.router, prefix="/api/nav", tags=["净值数据"])
app.include_router(dividends.router, prefix="/api/dividends", tags=["分红记录"])
app.include_router(holdings.router, prefix="/api/holdings", tags=["持仓汇总"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["数据分析"])
app.include_router(export.router, prefix="/api/export", tags=["数据导出"])
app.include_router(risk.router, prefix="/api/risk", tags=["风险管理"])
app.include_router(upload.router, prefix="/api/upload", tags=["文件上传"])


@app.get("/")
async def root():
    """API根路径"""
    return {
        "name": "净值产品台账管理系统 API",
        "version": "2.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    print("=" * 60)
    print("净值产品台账管理系统 v2.0 - API服务")
    print("=" * 60)
    print("服务启动中...")
    print("API地址: http://localhost:8001")
    print("API文档: http://localhost:8001/docs")
    print("=" * 60)

    uvicorn.run(app, host="0.0.0.0", port=8001)
