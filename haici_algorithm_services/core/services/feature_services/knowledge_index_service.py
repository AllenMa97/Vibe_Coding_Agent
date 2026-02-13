from haici_algorithm_services.api.schemas.feature_schemas.knowledge_index_schemas import (
    KnowledgeIndexRequest, KnowledgeIndexResponse
)
from haici_algorithm_services.core.llm_prompt.features.knowledge_index_prompt import get_knowledge_index_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest

class KnowledgeIndexService:
    async def generate(self, request: KnowledgeIndexRequest) -> KnowledgeIndexResponse:
        prompt = get_knowledge_index_prompt(request.user_input, request.content)
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.3
        )
        result = await llm_client_singleton.call_llm(llm_request)  # 得到的KnowledgeIndexResponseData
        return KnowledgeIndexResponse(data=result)

