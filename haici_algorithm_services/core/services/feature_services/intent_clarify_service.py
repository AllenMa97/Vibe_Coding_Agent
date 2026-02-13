from haici_algorithm_services.api.schemas.feature_schemas.intent_clarify_schemas import (
    IntentClarifyRequest, IntentClarifyResponseData, IntentClarifyResponse
)
from haici_algorithm_services.core.llm_prompt.features.intent_clarify_prompt import get_intent_clarify_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

class IntentClarifyService:
    """意图澄清Service"""
    async def clarify(self, request: IntentClarifyRequest) -> IntentClarifyResponse:
        """执行意图澄清"""
        # 1. 获取Prompt

        prompt = get_intent_clarify_prompt(
            user_input=request.user_input,
            recognized_first_level_intent=request.recognized_first_level_intent,
            recognized_second_level_intent=request.recognized_second_level_intent,
            recognized_entities=request.recognized_entities,
            context=request.context
        )
        # 2. 调用LLM（中等温度，兼顾创造性和稳定性）
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.5,
            response_format={"type": "json_object"}
        )
        llm_result = await llm_client_singleton.call_llm(llm_request)  # 得到的IntentClarifyResponseData
        logger.info(f"意图澄清结果：{llm_result}")

        # 3. 转换为结构化数据
        try:
            return IntentClarifyResponse(data=llm_result)
        except Exception as e:
            # logger.error(f"意图澄清结果解析失败：{e}")
            tmp_data =  IntentClarifyResponseData(
                first_level_intent='',
                second_level_intent='',
                need_clarify=False,
                clarify_question="",
                clarify_suggestions=[]
            )
            return IntentClarifyResponse(
                code=500,
                msg=f"意图澄清结果解析失败：{e}",
                data=tmp_data
            )
