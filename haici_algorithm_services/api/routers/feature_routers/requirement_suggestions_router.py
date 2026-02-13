#  需求推荐器（对用户进行需求提议）
from fastapi import APIRouter
from haici_algorithm_services.api.schemas.feature_schemas.requirement_suggestions_schemas import (
    RequirementSuggestionsRequest, RequirementSuggestionsResponse
)
from haici_algorithm_services.core.services.feature_services.requirement_suggestions_service import RequirementSuggestionsService

router = APIRouter(prefix="/api/v1/feature/requirement_suggestions", tags=["需求提议器"])
service = RequirementSuggestionsService()

@router.post("/suggestions", response_model=RequirementSuggestionsResponse)
async def requirement_suggestions(request: RequirementSuggestionsRequest):
    result = await service.suggestions(request)
    return result