from fastapi import FastAPI
from api.routers.main_router import main_router
from utils.logger import get_logger
from utils.llm_client import llm_client_singleton
from fastapi.middleware.cors import CORSMiddleware
from api.routers.feature_routers import (
    business_domain_router,
    dialog_summary_router,
    entity_recognize_router,
    free_chat_router,
    function_planner_router,
    intent_clarify_router,
    intent_recognize_router,
    knowledge_index_router,
    rag_router,
    requirement_fill_router,
    requirement_generation_router,
    requirement_modifier_router,
    requirement_suggestions_router,
    requirement_template_router,
    schema_generator_router,
    schema_modify_router,
    schema_recommend_router,
    schema_semantic_router,
    schema_syntax_calibrator_router,
    schema_syntax_validator_router,
    text_summary_router,
    title_generation_router,
)

logger = get_logger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="VibeDAO API",
    description="对话驱动的低代码平台",
    version="1.0.0",
    docs_url="/api/docs",  # 标准化文档路径
    redoc_url="/api/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 测试用*，生产改前端域名
    allow_credentials=True,
    allow_methods=["POST", "OPTIONS"],  # 必须包含OPTIONS
    allow_headers=["Content-Type"],
)

# 注册路由（按业务模块分组，统一加版本前缀）
app.include_router(main_router)
app.include_router(business_domain_router.router)
app.include_router(dialog_summary_router.router)  # 对话摘要路由
app.include_router(entity_recognize_router.router)
app.include_router(free_chat_router.router)
app.include_router(function_planner_router.router)
app.include_router(intent_clarify_router.router)
app.include_router(intent_recognize_router.router)
app.include_router(knowledge_index_router.router)
app.include_router(rag_router.router)
app.include_router(requirement_fill_router.router)
app.include_router(requirement_generation_router.router)
app.include_router(requirement_modifier_router.router)
app.include_router(requirement_suggestions_router.router)
app.include_router(requirement_template_router.router)
app.include_router(schema_generator_router.router)
app.include_router(schema_modify_router.router)
app.include_router(schema_recommend_router.router)
app.include_router(schema_semantic_router.router)
app.include_router(schema_syntax_calibrator_router.router)
app.include_router(schema_syntax_validator_router.router)
app.include_router(text_summary_router.router)
app.include_router(title_generation_router.router)


# 可选：健康检查接口
@app.get("/health")
async def health_check():
    return {"status": "ok"}

# 替换原有@app.on_event("startup")/@app.on_event("shutdown")
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):
    # 原startup逻辑
    logger.info("VibeDAO API启动成功")
    yield
    # 原shutdown逻辑
    await llm_client_singleton.close()
    logger.info("VibeDAO API已关闭")
#
# # 启动事件
# @app.lifespan("startup")
# async def startup_event():
#     logger.info("VibeDAO 算法侧服务启动成功")
#
# # 关闭事件
# @app.lifespan("shutdown")
# async def shutdown_event():
#     await llm_client_singleton.close()
#     logger.info("VibeDAO 算法侧服务关闭成功")
#
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )