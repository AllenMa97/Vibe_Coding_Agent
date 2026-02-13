from haici_algorithm_services.api.schemas.feature_schemas.schema_semantic_schemas import (
    SchemaSemanticRequest, SchemaSemanticResponse
)
from haici_algorithm_services.core.llm_prompt.features.schema_semantic_prompt import get_schema_semantic_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)
class SchemaSemanticService:
    async def explain(self, request: SchemaSemanticRequest) -> SchemaSemanticResponse:
        prompt = get_schema_semantic_prompt(request.user_input, request.low_code_platform_schema)
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.4,
            response_format={"type": "json_object"}
        )
        data = await llm_client_singleton.call_llm(llm_request) # 得到SchemaSemanticResponseData
        logger.info(f"Schema语义解析结果：{data}")

        return SchemaSemanticResponse(data=data)



