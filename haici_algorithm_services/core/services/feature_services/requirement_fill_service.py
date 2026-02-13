# 需求文档模板填充
from haici_algorithm_services.api.schemas.feature_schemas.requirement_fill_schemas import (
    RequirementFillRequest, RequirementFillResponse
)
from haici_algorithm_services.core.llm_prompt.features.requirement_fill_prompt import get_requirement_fill_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger


logger = get_logger(__name__)

class RequirementFillService:
    async def fill(self, request: RequirementFillRequest) -> RequirementFillResponse:
        prompt = get_requirement_fill_prompt(document=request.document, user_input=request.user_input, context=request.context)
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.5
        )
        result = await llm_client_singleton.call_llm(llm_request)  # 得到的RequirementFillResponseData
        logger.info(f"需求文档模板填充结果：{result}")

        return RequirementFillResponse(data=result)
