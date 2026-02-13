#  需求文档模板填充器
from fastapi import APIRouter
from haici_algorithm_services.api.schemas.feature_schemas.requirement_fill_schemas import (
    RequirementFillRequest, RequirementFillResponse
)
from haici_algorithm_services.core.services.feature_services.requirement_fill_service import RequirementFillService

router = APIRouter(prefix="/api/v1/feature/requirement_fill", tags=["需求文档模板填充器"])
service = RequirementFillService()

@router.post("/fill", response_model=RequirementFillResponse)
async def fill_template(request: RequirementFillRequest):
    result = await service.fill(request)
    return result