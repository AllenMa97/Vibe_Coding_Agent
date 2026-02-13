from haici_algorithm_services.api.schemas.feature_schemas.rag_schemas import RAGRequest, RAGResponse
from haici_algorithm_services.core.llm_prompt.features.rag_prompt import get_rag_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest

class RAGService:
    async def query(self, request: RAGRequest) -> RAGResponse:
        prompt = get_rag_prompt(request.user_input, request.context)
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.3
        )
        result = await llm_client_singleton.call_llm(llm_request) # RAGResponseData
        return RAGResponse(data=result)