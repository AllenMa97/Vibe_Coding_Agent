from haici_algorithm_services.api.schemas.feature_schemas.intent_recognize_schemas import (
    IntentRecognizeRequest,
    IntentRecognizeResponse,
    IntentRecognizeResponseData,
)
from haici_algorithm_services.core.llm_prompt.features.intent_recognize_prompt import get_intent_recognize_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

class IntentRecognizeService:
    """意图识别Service（适配小白用户）"""
    async def recognize(self, request: IntentRecognizeRequest) -> IntentRecognizeResponse:
        """
        执行意图识别
        :param request: 意图识别请求
        :return: 结构化意图结果
        """
        # 1. 获取Prompt
        prompt = get_intent_recognize_prompt(
            user_input=request.user_input,
            context=request.context
        )
        # logger.debug(f"意图识别Prompt：{prompt}")

        # 2. 调用LLM（低温度保证稳定性）
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.2,
            response_format={"type": "json_object"}  # 强制JSON输出
        )
        llm_result = await llm_client_singleton.call_llm(llm_request) # 得到IntentRecognizeResponseData
        logger.info(f"意图识别结果：{llm_result}")

        # 3. 转换为结构化数据（容错处理）
        try:
            return IntentRecognizeResponse(data=llm_result)
        except KeyError as e:
            # logger.error(f"意图识别结果字段缺失：{e}")
            # 降级返回（保证服务可用）
            tmp_data = IntentRecognizeResponseData(
                first_level_intent="咨询",
                second_level_intent="未明确",
                confidence=0.0,
            )
            return IntentRecognizeResponse(
                code=500,
                msg=f"意图识别结果字段缺失：{e}",
                data=tmp_data
            )

