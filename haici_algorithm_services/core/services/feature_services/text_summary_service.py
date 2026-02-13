from haici_algorithm_services.api.schemas.feature_schemas.text_summary_schemas import TextSummaryRequest, TextSummaryResponseData, TextSummaryResponse
from haici_algorithm_services.core.llm_prompt.features.text_summary_prompt import get_text_summary_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

class TextSummaryService:
    """文本摘要Service"""
    async def generate(self, request: TextSummaryRequest) -> TextSummaryResponse:
        """生成文本摘要"""
        # 1. 获取Prompt
        prompt = get_text_summary_prompt(user_input=request.user_input)

        # 2. 调用LLM
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        llm_result = await llm_client_singleton.call_llm(llm_request)
        logger.info(f"文本摘要结果：{llm_result}")

        # 3. 转换为结构化数据
        try:
            data = TextSummaryResponseData(
                summary=llm_result.get("summary", ""),
                key_points=llm_result.get("key_points", [])[:5]  # 限制最多5个要点
            )
            return TextSummaryResponse(data=data)
        except Exception as e:
            logger.error(f"文本摘要结果解析失败：{e}")
            # 降级：直接截取用户输入前50字
            data = TextSummaryResponseData(
                summary=request.user_input[:50],
                key_points=[request.user_input[:20]]
            )
            return TextSummaryResponse(
                code=500,
                msg=f"文本摘要结果解析失败：{e}， 直接截取用户输入前50字作为摘要，前20字作为关键点",
                data=data
            )