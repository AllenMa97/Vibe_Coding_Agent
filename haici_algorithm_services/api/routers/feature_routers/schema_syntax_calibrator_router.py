# Schema 文件语法校准器

from fastapi import APIRouter
from haici_algorithm_services.api.schemas.feature_schemas.schema_syntax_calibrator_schemas import (
    SchemaSyntaxCalibratorRequest, SchemaSyntaxCalibratorResponse
)
from haici_algorithm_services.core.services.feature_services.schema_syntax_calibrator_service import SchemaSyntaxCalibratorService

router = APIRouter(prefix="/api/v1/feature/schema_calibrate", tags=["Schema语法校准器"])
service = SchemaSyntaxCalibratorService()

@router.post("/calibrate", response_model=SchemaSyntaxCalibratorResponse)
async def calibrate_schema(request: SchemaSyntaxCalibratorRequest):
    result = await service.calibrate(request)
    return result