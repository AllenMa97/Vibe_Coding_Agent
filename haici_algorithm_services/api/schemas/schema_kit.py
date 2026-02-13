from .feature_schemas.business_domain_schemas import BusinessDomainRequest, BusinessDomainResponse
from .feature_schemas.dialog_summary_schema import DialogSummaryRequest, DialogSummaryResponse
from .feature_schemas.entity_recognize_schemas import EntityRecognizeRequest, EntityRecognizeResponse
from .feature_schemas.free_chat_schemas import FreeChatRequest, FreeChatResponse
from .feature_schemas.intent_clarify_schemas import IntentClarifyRequest, IntentClarifyResponse
from .feature_schemas.intent_recognize_schemas import IntentRecognizeRequest, IntentRecognizeResponse
from .feature_schemas.knowledge_index_schemas import KnowledgeIndexRequest, KnowledgeIndexResponse
from .feature_schemas.rag_schemas import RAGRequest, RAGResponse
from .feature_schemas.requirement_fill_schemas import RequirementFillRequest, RequirementFillResponse
from .feature_schemas.requirement_modify_schemas import RequirementModifyRequest, RequirementModifyResponse
from .feature_schemas.requirement_template_schemas import RequirementTemplateRequest, RequirementTemplateResponse
from .feature_schemas.schema_generator_schemas import SchemaGeneratorRequest, SchemaGeneratorResponse
from .feature_schemas.schema_modify_schemas import SchemaModifyRequest, SchemaModifyResponse
from .feature_schemas.schema_recommend_schemas import SchemaRecommendRequest, SchemaRecommendResponse
from .feature_schemas.schema_semantic_schemas import SchemaSemanticRequest, SchemaSemanticResponse
from .feature_schemas.schema_syntax_calibrator_schemas import SchemaSyntaxCalibratorRequest, SchemaSyntaxCalibratorResponse
from .feature_schemas.schema_syntax_validator_schemas import SchemaSyntaxValidatorRequest, SchemaSyntaxValidatorResponse
from .feature_schemas.text_summary_schemas import TextSummaryRequest, TextSummaryResponse

# 核心映射：「Prompt中你的功能名」→ 对应Pydantic模型（入参/出参）
# 关键：功能名必须和function_planner_prompt.py中写的完全一致！
SCHEMA_MAPPING = {
    "business_domain": {"description": "业务领域识别", "input": BusinessDomainRequest, "output": BusinessDomainResponse},  # 若无单独入参/出参，直接写同一个模型
    "dialog_summary": {"description": "对话摘要生成器", "input": DialogSummaryRequest, "output": DialogSummaryResponse},
    "entity_recognize": {"description": "实体识别", "input": EntityRecognizeRequest, "output": EntityRecognizeResponse},
    "free_chat": {"description": "闲聊", "input": FreeChatRequest, "output": FreeChatResponse},
    "intent_clarify": {"description": "意图澄清", "input": IntentClarifyRequest, "output": IntentClarifyResponse},
    "intent_recognize": {"description": "意图识别", "input": IntentRecognizeRequest, "output": IntentRecognizeResponse},
    "knowledge_index": {"description": "知识库检索索引生成器", "input": KnowledgeIndexRequest, "output": KnowledgeIndexResponse},
    "rag": {"description": "检索增强生成", "input": RAGRequest, "output": RAGResponse},
    "requirement_fill": {"description": "需求文档填充器", "input": RequirementFillRequest, "output": RequirementFillResponse},
    "requirement_modify": {"description": "需求文档修改器", "input": RequirementModifyRequest, "output": RequirementModifyResponse},
    "requirement_template": {"description": "需求文档模板生成器", "input": RequirementTemplateRequest, "output": RequirementTemplateResponse},
    "schema_generator": {"description": "Schema JSON字符串生成器", "input": SchemaGeneratorRequest, "output": SchemaGeneratorResponse},
    "schema_modify": {"description": "语义驱动的语义Schema JSON字符串修改器", "input": SchemaModifyRequest, "output": SchemaModifyResponse},
    "schema_recommend": {"description": "示例Schema JSON字符串推荐器", "input": SchemaRecommendRequest, "output": SchemaRecommendResponse},
    "schema_semantic": {"description": "Schema JSON字符串语义理解器", "input": SchemaSemanticRequest, "output": SchemaSemanticResponse},
    "schema_syntax_calibrator": {"description": "Schema JSON字符串语法校准器", "input": SchemaSyntaxCalibratorRequest, "output": SchemaSyntaxCalibratorResponse},
    "schema_syntax_validator": {"description": "Schema JSON字符串语法校验器", "input": SchemaSyntaxValidatorRequest, "output": SchemaSyntaxValidatorResponse},
    "text_summary": {"description": "文本摘要生成器", "input": TextSummaryRequest, "output": TextSummaryResponse},
}

def get_pydantic_json_schema(model) -> str:
    """
    从Pydantic模型提取JSON Schema（和FastAPI/你的项目校验逻辑完全一致）
    无需修改，直接使用
    """
    return model.model_json_schema()

def get_schema_by_func_name(func_name: str) -> dict:
    """
    根据功能名获取对应入参/出参的JSON Schema
    :param func_name: 必须和SCHEMA_MAPPING中的key、Prompt中的功能名一致
    :return: {"input_schema": 入参Schema, "output_schema": 出参Schema}
    """
    if func_name not in SCHEMA_MAPPING:
        raise ValueError(f"功能名{func_name}未在SCHEMA_MAPPING中注册，请检查schema_kit.py")
    model_map = SCHEMA_MAPPING[func_name]
    return {
        "description": model_map["description"],
        "input_schema": get_pydantic_json_schema(model_map["input"]),
        "output_schema": get_pydantic_json_schema(model_map["output"])
    }