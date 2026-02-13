#  语义驱动的语义 Schema 文件修改器
from fastapi import APIRouter
from haici_algorithm_services.api.schemas.feature_schemas.schema_modify_schemas import (
    SchemaModifyRequest, SchemaModifyResponse
)
from haici_algorithm_services.core.services.feature_services.schema_modify_service import SchemaModifyService

router = APIRouter(prefix="/api/v1/feature/schema_modify", tags=["语义驱动Schema修改器"])
service = SchemaModifyService()

@router.post("/modify", response_model=SchemaModifyResponse)
async def modify_schema(request: SchemaModifyRequest):
    result = await service.modify(request)
    return result