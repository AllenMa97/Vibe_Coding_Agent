# 知识库检索索引生成器
from fastapi import APIRouter
from haici_algorithm_services.api.schemas.feature_schemas.knowledge_index_schemas import (
    KnowledgeIndexRequest, KnowledgeIndexResponse
)
from haici_algorithm_services.core.services.feature_services.knowledge_index_service import KnowledgeIndexService

router = APIRouter(prefix="/api/v1/feature/knowledge_index", tags=["知识库检索索引生成器"])
service = KnowledgeIndexService()

@router.post("/generate", response_model=KnowledgeIndexResponse)
async def generate_index(request: KnowledgeIndexRequest):
    result = await service.generate(request)
    return result