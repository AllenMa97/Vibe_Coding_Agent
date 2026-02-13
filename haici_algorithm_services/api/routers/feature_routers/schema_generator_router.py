# Schema 文件生成器

from fastapi import APIRouter
from haici_algorithm_services.api.schemas.feature_schemas.schema_generator_schemas import (
    SchemaGeneratorRequest,
    SchemaGeneratorResponse
)
from haici_algorithm_services.core.services.feature_services.schema_generator_service import SchemaGeneratorService
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

# Schema生成路由
router = APIRouter(
    prefix="/api/v1/feature/schema_generator",
    tags=["核心功能 - Schema文件生成器"]
)

# 初始化Service
schema_service = SchemaGeneratorService()

@router.post("/generate", response_model=SchemaGeneratorResponse)
async def generate_schema(request: SchemaGeneratorRequest):
    """
    Schema生成API（小白友好版）
    - 输入：用户小白语言需求 + 已识别意图/实体
    - 输出：兼容低代码引擎的Schema + 小白语言解释
    """
    logger.info(f"Schema生成请求 - session_id: {request.session_id}, user_demand: {request.user_demand[:50]}")
    result = await schema_service.generate(request)
    return result

