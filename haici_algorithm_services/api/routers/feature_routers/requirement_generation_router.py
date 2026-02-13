#  需求文档生成器
from fastapi import APIRouter
from haici_algorithm_services.api.schemas.feature_schemas.requirement_generation_schemas import (
    RequirementGenerationRequest, RequirementGenerationResponse
)
from haici_algorithm_services.core.services.feature_services.requirement_generation_service import RequirementGenerationService
from haici_algorithm_services.utils.logger import get_logger

router = APIRouter(prefix="/api/v1/feature/requirement_generation", tags=["需求文档生成器"])
service = RequirementGenerationService()

@router.post("/generation", response_model=RequirementGenerationResponse)
async def generation(request: RequirementGenerationRequest):
    result = await service.generation(request)
    return result