from haici_algorithm_services.api.schemas.feature_schemas.schema_syntax_calibrator_schemas import (
    SchemaSyntaxCalibratorRequest, SchemaSyntaxCalibratorResponse
)
from haici_algorithm_services.core.llm_prompt.features.schema_syntax_calibrator_prompt import get_schema_syntax_calibrator_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

class SchemaSyntaxCalibratorService:
    async def calibrate(self, request: SchemaSyntaxCalibratorRequest) -> SchemaSyntaxCalibratorResponse:
        errors_str = "\n".join(request.errors)
        prompt = get_schema_syntax_calibrator_prompt(request.low_code_platform_schema, errors_str)
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        data = await llm_client_singleton.call_llm(llm_request)
        logger.info(f"Schema矫正结果：{data}")

        return SchemaSyntaxCalibratorResponse(
            data = data
        )




