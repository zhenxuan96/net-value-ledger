# 净值产品台账管理系统 v2.0

全新的净值产品台账管理系统，采用 Vue3 + FastAPI 前后端分离架构。

## 技术栈

### 后端
- FastAPI - 现代化Python Web框架
- SQLAlchemy - ORM
- SQLite - 数据库
- Pydantic - 数据验证

### 前端
- Vue 3 - 渐进式JavaScript框架
- Vite - 下一代前端构建工具
- Element Plus - Vue3组件库
- ECharts - 数据可视化
- Pinia - 状态管理
- Axios - HTTP客户端

## 功能特性

### 核心功能
- 产品管理（增删改查）
- 净值数据录入与展示
- 交易记录管理
- 分红记录管理
- 持仓汇总计算
- Excel导入导出

### 数据分析
- 数据看板（实时统计）
- 净值走势对比图
- 收益排行榜
- 产品表现分析
- 持仓分布饼图

### UI特性
- 响应式设计（适配桌面/平板/手机）
- 现代化界面
- 流畅的过渡动画
- 表格支持固定列、排序

## 快速开始

### 环境要求
- Python 3.8+
- Node.js 16+

### 安装后端
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### 安装前端
```bash
cd frontend
npm install
npm run dev
```

### 一键启动
双击 `start-all.bat` 即可同时启动前后端服务

## 访问地址
- 前端页面: http://localhost:5173
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

## 项目结构
```
净值台账系统-v2/
├── backend/                 # 后端代码
│   ├── main.py             # FastAPI入口
│   ├── database.py         # 数据库配置
│   ├── schemas.py          # 数据模型
│   ├── routers/            # API路由
│   └── requirements.txt    # Python依赖
│
├── frontend/               # 前端代码
│   ├── src/
│   │   ├── api/           # API调用
│   │   ├── components/    # 公共组件
│   │   ├── views/         # 页面视图
│   │   ├── stores/        # Pinia状态
│   │   ├── router/        # 路由配置
│   │   └── assets/        # 静态资源
│   ├── package.json
│   └── vite.config.js
│
├── start-all.bat           # 一键启动脚本
└── README.md              # 项目说明
```

## 开发计划

- [x] 项目架构设计
- [x] 后端API搭建
- [x] 前端框架搭建
- [x] 核心业务功能实现
- [x] 数据分析功能
- [ ] Excel导入功能
- [ ] 用户认证系统
- [ ] 数据备份功能

## License
MIT
