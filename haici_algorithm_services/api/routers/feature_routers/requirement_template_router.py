from fastapi import APIRouter
from haici_algorithm_services.api.schemas.feature_schemas.requirement_template_schemas import (
    RequirementTemplateRequest, RequirementTemplateResponse
)
from haici_algorithm_services.core.services.feature_services.requirement_template_service import RequirementTemplateService

router = APIRouter(prefix="/api/v1/feature/requirement_template", tags=["需求文档模板生成器"])
service = RequirementTemplateService()

@router.post("/generate", response_model=RequirementTemplateResponse)
async def generate_template(request: RequirementTemplateRequest):
    result = await service.generate(request)
    return result