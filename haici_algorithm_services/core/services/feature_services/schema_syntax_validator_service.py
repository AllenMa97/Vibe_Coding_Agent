from haici_algorithm_services.api.schemas.feature_schemas.schema_syntax_validator_schemas import (
    SchemaSyntaxValidatorRequest, SchemaSyntaxValidatorResponse
)
from haici_algorithm_services.core.llm_prompt.features.schema_syntax_validator_prompt import get_schema_syntax_validator_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
import json

from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

class SchemaSyntaxValidatorService:
    async def validate(self, request: SchemaSyntaxValidatorRequest) -> SchemaSyntaxValidatorResponse:
        # 先做基础 JSON 校验
        try:
            json.loads(request.low_code_platform_schema)
        except json.JSONDecodeError as e:
            return SchemaSyntaxValidatorResponse(
                code=500,
                msg="schema syntax validator service error: 基础 JSON 校验 失败，请检查传入的数据",
                data={"error": ['基础 JSON 校验 失败，请检查传入的数据']},
            )
        # 再用 LLM 做业务规则校验
        prompt = get_schema_syntax_validator_prompt(request.user_input, request.context, request.low_code_platform_schema)
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.2,
            response_format={"type": "json_object"}
        )
        data = await llm_client_singleton.call_llm(llm_request) # 得到的是SchemaSyntaxValidatorResponseData
        logger.info(f"Schema验证结果：{data}")

        return SchemaSyntaxValidatorResponse(
            code=200,
            msg="schema syntax validator success",
            data=data,
        )
