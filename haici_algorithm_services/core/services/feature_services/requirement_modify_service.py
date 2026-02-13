from haici_algorithm_services.api.schemas.feature_schemas.requirement_modify_schemas import (
    RequirementModifyRequest, RequirementModifyResponse
)
from haici_algorithm_services.core.llm_prompt.features.requirement_modify_prompt import get_requirement_modify_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

class RequirementModifyService:
    async def modify(self, request: RequirementModifyRequest) -> RequirementModifyResponse:
        prompt = get_requirement_modify_prompt(request.document, request.user_input, request.context, request.data)
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.5
        )

        result = await llm_client_singleton.call_llm(llm_request)  # 得到 RequirementModifyResponseData

        logger.info(f"需求文档修改结果：{result}")

        return RequirementModifyResponse(data=result)