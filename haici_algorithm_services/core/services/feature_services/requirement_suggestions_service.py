# 需求提议器
from haici_algorithm_services.api.schemas.feature_schemas.requirement_suggestions_schemas import RequirementSuggestionsRequest, RequirementSuggestionsResponse
from haici_algorithm_services.core.llm_prompt.features.requirement_suggestions_prompt import get_requirement_suggestion_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

class RequirementSuggestionsService:
    async def suggestions(self, request: RequirementSuggestionsRequest) -> RequirementSuggestionsResponse:
        domain = request.business_domain or "通用"
        prompt = get_requirement_suggestion_prompt(domain,
                                                   request.user_input,
                                                   request.context,
                                                   request.first_level_intent,
                                                   request.second_level_intent,
                                                   request.data, # 建议传
                                                   )
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.7
        )
        result = await llm_client_singleton.call_llm(llm_request)
        logger.info(f"需要给用户的提议：{result}")

        if 'suggestions' in result:
            return RequirementSuggestionsResponse(data={'suggestions': result['suggestions']})
        elif 'raw_content' in result:
            return RequirementSuggestionsResponse(data={'suggestions': result['raw_content']})


