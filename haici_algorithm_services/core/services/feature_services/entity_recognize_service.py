from haici_algorithm_services.api.schemas.feature_schemas.entity_recognize_schemas import EntityRecognizeRequest, EntityRecognizeResponseData, EntityRecognizeResponse
from haici_algorithm_services.core.llm_prompt.features.entity_recognize_prompt import get_entity_recognize_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

class EntityRecognizeService:
    """实体识别Service"""
    async def recognize(self, request: EntityRecognizeRequest) -> EntityRecognizeResponse:
        """执行实体识别"""
        # 1. 获取Prompt
        prompt = get_entity_recognize_prompt(
            user_input=request.user_input,
            context=request.context,
        )

        # 2. 调用LLM
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.2,
            response_format={"type": "json_object"}
        )
        llm_result = await llm_client_singleton.call_llm(llm_request)
        logger.info(f"实体识别结果：{llm_result}")

        # 3. 转换为结构化数据（容错）
        try:
            tmp = EntityRecognizeResponseData(
                entities=llm_result.get("entities", []),
                entity_count=llm_result.get("entity_count", 0),
            )
            return EntityRecognizeResponse(
                code=200,
                msg="success",
                data=tmp
            )

        except Exception as e:
            logger.error(f"实体识别结果解析失败：{str(e)}")
            tmp = EntityRecognizeResponseData([], 0)
            return EntityRecognizeResponse(
                code=500,
                msg=f"实体识别结果解析失败：{str(e)}",
                data=tmp
            )