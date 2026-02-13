# 需求文档修改器

from fastapi import APIRouter
from haici_algorithm_services.api.schemas.feature_schemas.requirement_modify_schemas import (
    RequirementModifyRequest, RequirementModifyResponse
)
from haici_algorithm_services.core.services.feature_services.requirement_modify_service import RequirementModifyService

router = APIRouter(prefix="/api/v1/feature/requirement_modify", tags=["需求文档修改器"])
service = RequirementModifyService()

@router.post("/modify", response_model=RequirementModifyResponse)
async def modify_document(request: RequirementModifyRequest):
    result = await service.modify(request)
    return result