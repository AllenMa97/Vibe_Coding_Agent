# Schema 文件语法校验器

from fastapi import APIRouter
from haici_algorithm_services.api.schemas.feature_schemas.schema_syntax_validator_schemas import (
    SchemaSyntaxValidatorRequest, SchemaSyntaxValidatorResponse
)
from haici_algorithm_services.core.services.feature_services.schema_syntax_validator_service import SchemaSyntaxValidatorService


router = APIRouter(prefix="/api/v1/feature/schema_syntax_validator", tags=["Schema语法校验器"])
service = SchemaSyntaxValidatorService()

@router.post("/validate", response_model=SchemaSyntaxValidatorResponse)
async def validate_schema(request: SchemaSyntaxValidatorRequest):
    result = await service.validate(request)
    return result