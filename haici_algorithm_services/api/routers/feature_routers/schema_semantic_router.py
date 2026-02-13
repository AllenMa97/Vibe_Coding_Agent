# Schema 文件语义理解器

from fastapi import APIRouter
from haici_algorithm_services.api.schemas.feature_schemas.schema_semantic_schemas import (
    SchemaSemanticRequest, SchemaSemanticResponse
)
from haici_algorithm_services.core.services.feature_services.schema_semantic_service import SchemaSemanticService

router = APIRouter(prefix="/api/v1/feature/schema_semantic", tags=["Schema语义理解器"])
service = SchemaSemanticService()

@router.post("/explain", response_model=SchemaSemanticResponse)
async def explain_schema(request: SchemaSemanticRequest):
    result = await service.explain(request)
    return result