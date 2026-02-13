# 示例 Schema 文件推荐器
from fastapi import APIRouter
from haici_algorithm_services.api.schemas.feature_schemas.schema_recommend_schemas import (
    SchemaRecommendRequest, SchemaRecommendResponse
)
from haici_algorithm_services.core.services.feature_services.schema_recommend_service import SchemaRecommendService

router = APIRouter(prefix="/api/v1/feature/schema_recommend", tags=["示例Schema推荐器"])
service = SchemaRecommendService()

@router.post("/recommend", response_model=SchemaRecommendResponse)
async def recommend_schema(request: SchemaRecommendRequest):
    result = await service.recommend(request)
    return result