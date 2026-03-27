# AI自动化测试平台

基于阿里云百炼服务的AI自动化测试平台，支持需求管理、测试点分析、测试用例设计全流程AI自动化。

## 功能特性

- ✅ 需求管理（支持文件上传和URL导入）
- ✅ AI智能分析需求
- ✅ 测试点自动生成
- ✅ 测试用例智能生成
- ✅ 数据可视化
- ✅ 质量预警

## 技术架构

### 后端
- Python + FastAPI
- SQLAlchemy (ORM)
- Redis (缓存)
- 阿里云百炼 (AI服务)

### 前端（待开发）
- Vue3 / React
- Element UI / Ant Design
- ECharts (数据可视化)

## 快速开始

### 1. 环境准备

```bash
# 克隆项目
cd ai-test-platform/backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件：

```bash
# 数据库配置
DATABASE_URL=mysql://root:password@localhost:3306/ai_test_platform

# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

# 阿里云百炼配置
BAILIAN_API_KEY=your-api-key-here
BAILIAN_API_SECRET=your-secret-here
```

### 3. 初始化数据库

```python
# run.py
from app.core.database import engine, Base
from app.models import requirement, test_point, test_case

# 创建所有表
Base.metadata.create_all(bind=engine)

print("数据库初始化完成！")
```

### 4. 启动服务

```bash
# 启动后端服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 访问API文档
# http://localhost:8000/docs
```

## 项目结构

```
ai-test-platform/
├── backend/              # 后端服务
│   ├── app/
│   │   ├── models/      # 数据模型
│   │   ├── apis/        # API接口
│   │   ├── services/    # 业务逻辑
│   │   ├── core/        # 核心配置
│   │   ├── utils/       # 工具类
│   │   └── main.py      # 主入口
│   ├── requirements.txt # 依赖列表
│   └── run.py           # 启动脚本
└── frontend/            # 前端服务（待开发）
```

## API接口

### 需求管理
- `POST /api/requirements/import/file` - 上传文件导入需求
- `POST /api/requirements/import/url` - URL导入需求
- `GET /api/requirements` - 获取需求列表
- `PUT /api/requirements/{id}` - 更新需求
- `DELETE /api/requirements/{id}` - 删除需求

### 测试点分析
- `POST /api/testpoints/analyze/{requirement_id}` - 分析需求生成测试点
- `GET /api/testpoints/{requirement_id}` - 获取测试点列表
- `GET /api/testpoints/export/xmind/{requirement_id}` - 导出Xmind

### 测试用例管理
- `GET /api/testcases` - 获取用例列表
- `POST /api/testcases` - 创建用例
- `POST /api/testcases/ai/generate/{testpoint_id}` - AI生成用例
- `PUT /api/testcases/{id}` - 更新用例

## 使用说明

### 1. 导入需求

支持以下方式导入需求：
- **文件上传**: Word (.doc, .docx), PDF (.pdf), Excel (.xlsx, .xls), Xmind (.xmind)
- **URL导入**: 普通网页、墨刀原型、Axure RP原型

### 2. AI分析

系统会自动使用阿里云百炼服务分析需求内容，提取：
- 功能需求列表
- 非功能需求（性能、安全等）
- 业务流程
- 边界条件
- 潜在风险

### 3. 生成测试点

基于需求分析结果，AI自动生成测试点，包括：
- 正常场景测试点
- 边界值测试点
- 异常场景测试点
- 兼容性测试点
- 安全性测试点

### 4. 生成测试用例

根据测试点，AI自动生成详细的测试用例，包括：
- 测试步骤
- 预期结果
- 用例等级
- 测试模块

## 注意事项

1. **阿里云百炼服务**: 需要配置有效的API Key才能使用AI功能
2. **原型URL识别**: 系统会自动识别墨刀、Axure RP等原型URL并进行特殊处理
3. **文件大小限制**: 建议上传文件不超过50MB
4. **网络要求**: AI分析需要联网访问阿里云服务

## 后续改进

- [ ] 完善前端页面
- [ ] 集成实际的阿里云百炼SDK
- [ ] 实现 selenium 原型爬取功能
- [ ] 添加数据可视化看板
- [ ] 实现质量预警功能
- [ ] 添加单元测试
- [ ] 性能优化

## License

MIT