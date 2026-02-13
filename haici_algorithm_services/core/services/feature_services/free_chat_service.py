from haici_algorithm_services.api.schemas.feature_schemas.free_chat_schemas import FreeChatRequest, FreeChatResponse
from haici_algorithm_services.core.llm_prompt.features.free_chat_prompt import get_chitchat_prompt, get_requirement_suggestions_polish_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest

class FreeChatService:
    async def chat(self, request: FreeChatRequest) -> FreeChatResponse:
        prompt = get_chitchat_prompt(request.user_input, request.context)
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.7
        )
        tmp = await llm_client_singleton.call_llm(llm_request) # 得到的是FreeChatResponseData
        result = FreeChatResponse(data=tmp)
        return result

    async def requirement_suggestions_polish(self, requirement_suggestions_list):
        # 将列表转为清晰的Markdown无序列表字符串，而非原生list的str形式
        suggestions_md = "\n- ".join([s.strip() for s in requirement_suggestions_list])
        suggestions_md = f"- {suggestions_md}"  # 补全第一条的前缀
        prompt = get_requirement_suggestions_polish_prompt(suggestions_str = suggestions_md)
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.7
        )
        tmp = await llm_client_singleton.call_llm(llm_request)
        return tmp['raw_content']
