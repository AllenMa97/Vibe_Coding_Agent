from haici_algorithm_services.api.schemas.feature_schemas.schema_modify_schemas import (
    SchemaModifyRequest, SchemaModifyResponse
)
from haici_algorithm_services.core.llm_prompt.features.schema_modify_prompt import get_schema_modify_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

class SchemaModifyService:
    async def modify(self, request: SchemaModifyRequest) -> SchemaModifyResponse:
        prompt = get_schema_modify_prompt(request.low_code_platform_schema, request.user_input, request.context)
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.5,
            response_format={"type": "json_object"}
        )
        data = await llm_client_singleton.call_llm(llm_request) # 得到SchemaModifyResponseData
        logger.info(f"Schema修改结果：{data}")

        return SchemaModifyResponse(data=data)




