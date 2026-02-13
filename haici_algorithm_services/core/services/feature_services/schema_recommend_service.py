from haici_algorithm_services.api.schemas.feature_schemas.schema_recommend_schemas import (
    SchemaRecommendRequest, SchemaRecommendResponse
)
from haici_algorithm_services.core.llm_prompt.features.schema_recommend_prompt import get_schema_recommend_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

class SchemaRecommendService:
    async def recommend(self, request: SchemaRecommendRequest) -> SchemaRecommendResponse:
        prompt = get_schema_recommend_prompt(request.user_input, request.context)
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.6,
            response_format={"type": "json_object"}
        )
        data = await llm_client_singleton.call_llm(llm_request)  # 得到SchemaRecommendResponseData
        logger.info(f"Schema推荐结果：{data}")

        return SchemaRecommendResponse(data=data)
