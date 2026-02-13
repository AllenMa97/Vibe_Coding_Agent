import json
from haici_algorithm_services.api.schemas.feature_schemas.schema_generator_schemas import (
    SchemaGeneratorRequest,
    SchemaGeneratorResponse
)
from haici_algorithm_services.core.llm_prompt.features.schema_generator_prompt import get_schema_generator_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

class SchemaGeneratorService:
    """Schema生成Service（需求文档驱动+回环适配）"""
    async def generate(self, **kwargs) -> SchemaGeneratorResponse:
        """
        生成Schema（支持直接调用/规划器调用）
        :param kwargs: 包含requirement_document/user_input/context/lang/data
        :return: 结构化Schema结果
        """
        # 1. 解析参数（兼容两种调用方式）
        if isinstance(kwargs.get("request"), SchemaGeneratorRequest):
            req = kwargs["request"]
            requirement_document = req.requirement_document
            user_input = req.user_input
            context = req.context
            lang = req.lang
            data = req.data
        else:
            requirement_document = kwargs.get("requirement_document", "")
            user_input = kwargs.get("user_input", "")
            context = kwargs.get("context", "")
            lang = kwargs.get("intent", "zh-CN")
            data = kwargs.get("entities", None)

        # 2. 获取Prompt
        prompt = get_schema_generator_prompt(
            requirement_document=requirement_document,
            user_input=user_input,
            context=context,
            lang=lang,
            data=data
        )
        # logger.debug(f"Schema生成Prompt：{prompt['user_prompt'][:200]}...")

        # 3. 调用LLM（中等温度，兼顾准确性和灵活性）
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.5,
            response_format={"type": "json_object"}  # 强制JSON输出
        )
        llm_result = await llm_client_singleton.call_llm(llm_request) # 得到SchemaGeneratorResponseData
        logger.info(f"Schema生成结果：{llm_result}")

        # 4. 结果校验与容错
        try:
            # 基础JSON校验
            schema_str = llm_result.get("schema", "{}")
            json.loads(schema_str)

            # 构建返回结果
            return SchemaGeneratorResponse(data=llm_result)
        except json.JSONDecodeError as e:
            # logger.error(f"LLM返回的Schema JSON格式错误：{e}")
            return SchemaGeneratorResponse(
                code=500,
                msg=f"LLM返回的Schema JSON格式错误：{e}"
            )
        except Exception as e:
            # logger.error(f"Schema生成失败：{e}")
            return SchemaGeneratorResponse(
                code=500,
                msg=f"Schema生成失败：{e}"
            )