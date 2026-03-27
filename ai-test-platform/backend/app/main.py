"""
主应用入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.apis import requirement_api, testpoint_api, testcase_api

# 创建FastAPI应用
app = FastAPI(
    title="AI自动化测试平台API",
    description="支持需求管理、测试点分析、测试用例设计的AI测试平台",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源（生产环境应该限制）
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(requirement_api.router, prefix="/api/requirements", tags=["需求管理"])
app.include_router(testpoint_api.router, prefix="/api/testpoints", tags=["测试点分析"])
app.include_router(testcase_api.router, prefix="/api/testcases", tags=["测试用例管理"])

@app.get("/")
async def root():
    return {
        "message": "AI自动化测试平台API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
