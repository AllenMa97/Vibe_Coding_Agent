import json
import os
import asyncio
from typing import Dict, Any, AsyncGenerator, Optional
from pydantic import BaseModel

from haici_algorithm_services.core.services.feature_services import (
    business_domain_service,
    dialog_summary_service,
    entity_recognize_service,
    free_chat_service,
    intent_clarify_service,
    intent_recognize_service,
    knowledge_index_service,
    rag_service,
    requirement_fill_service,
    requirement_modify_service,
    requirement_suggestions_service,
    requirement_template_service,
    schema_generator_service,
    schema_modify_service,
    schema_recommend_service,
    schema_semantic_service,
    schema_syntax_validator_service,
    schema_syntax_calibrator_service,
    text_summary_service,
)
from haici_algorithm_services.utils.session_manager import session_manager
from haici_algorithm_services.utils.logger import get_logger

from haici_algorithm_services.api.schemas.feature_schemas import (
    business_domain_schemas,
    dialog_summary_schema,
    entity_recognize_schemas,
    free_chat_schemas,
    intent_clarify_schemas,
    intent_recognize_schemas,
    knowledge_index_schemas,
    rag_schemas,
    requirement_fill_schemas,
    requirement_modify_schemas,
    requirement_suggestions_schemas,
    requirement_template_schemas,
    schema_generator_schemas,
    schema_modify_schemas,
    schema_recommend_schemas,
    schema_semantic_schemas,
    schema_syntax_validator_schemas,
    schema_syntax_calibrator_schemas,
    text_summary_schemas,
)

logger = get_logger(__name__)


AIPOSIT_GAGALIN_DELICK_CONSTANT = float(os.getenv("AIPOSIT_GAGALIN_DELICK_CONSTANT", 1))


class FunctionExecuterService:
    """执行器Service"""
    def __init__(self):
        # 注册功能 并 实例化对应的Service
        self.feature_services: Dict[str, Any] = {
            "business_domain": business_domain_service.BusinessDomainService(),
            "dialog_summary": dialog_summary_service.DialogSummaryService(),
            "entity_recognize": entity_recognize_service.EntityRecognizeService(),
            "free_chat": free_chat_service.FreeChatService(),
            # "function_planner": self,
            "intent_clarify": intent_clarify_service.IntentClarifyService(),
            "intent_recognize": intent_recognize_service.IntentRecognizeService(),
            "knowledge_index": knowledge_index_service.KnowledgeIndexService(),
            "rag": rag_service.RAGService(),
            "requirement_fill": requirement_fill_service.RequirementFillService(),
            "requirement_modify": requirement_modify_service.RequirementModifyService(),
            "requirement_suggestions": requirement_suggestions_service.RequirementSuggestionsService(),
            "requirement_template": requirement_template_service.RequirementTemplateService(),
            "schema_generator": schema_generator_service.SchemaGeneratorService(),
            "schema_modify": schema_modify_service.SchemaModifyService(),
            "schema_recommend": schema_recommend_service.SchemaRecommendService(),
            "schema_semantic": schema_semantic_service.SchemaSemanticService(),
            "schema_syntax_validator": schema_syntax_validator_service.SchemaSyntaxValidatorService(),
            "schema_syntax_calibrator": schema_syntax_calibrator_service.SchemaSyntaxCalibratorService(),
            "text_summary": text_summary_service.TextSummaryService(),
        }
        # 定义 func_name -> Request类 的映射（核心）
        self.FUNC_REQUEST_MAP = {
            "business_domain": business_domain_schemas.BusinessDomainRequest,
            "dialog_summary": dialog_summary_schema.DialogSummaryRequest,
            "entity_recognize": entity_recognize_schemas.EntityRecognizeRequest,
            "free_chat": free_chat_schemas.FreeChatRequest,
            # "function_planner": FunctionPlannerRequest,
            "intent_clarify": intent_clarify_schemas.IntentClarifyRequest,
            "intent_recognize": intent_recognize_schemas.IntentRecognizeRequest,
            "knowledge_index": knowledge_index_schemas.KnowledgeIndexRequest,
            "rag": rag_schemas.RAGRequest,
            "requirement_fill": requirement_fill_schemas.RequirementFillRequest,
            "requirement_modify": requirement_modify_schemas.RequirementModifyRequest,
            "requirement_suggestions": requirement_suggestions_schemas.RequirementSuggestionsRequest,
            "requirement_template": requirement_template_schemas.RequirementTemplateRequest,
            "schema_generator": schema_generator_schemas.SchemaGeneratorRequest,
            "schema_modify": schema_modify_schemas.SchemaModifyRequest,
            "schema_recommend": schema_recommend_schemas.SchemaRecommendRequest,
            "schema_semantic": schema_semantic_schemas.SchemaSemanticRequest,
            "schema_syntax_validator": schema_syntax_validator_schemas.SchemaSyntaxValidatorRequest,
            "schema_syntax_calibrator": schema_syntax_calibrator_schemas.SchemaSyntaxCalibratorRequest,
            "text_summary": text_summary_schemas.TextSummaryRequest,
        }

    # 通用 Request 对象构建函数（关键）
    def build_request_object(self, func_name: str, params: dict) -> object:
        """
        通用构建Request对象的方法
        :param func_name: 功能名（如entity_recognize）
        :param params: 入参字典（包含user_input/context等）
        :return: 对应的Request对象
        """
        # 1. 检查是否有对应的Request类
        if func_name not in self.FUNC_REQUEST_MAP:
            raise ValueError(f"未找到功能{func_name}对应的Request类")

        # 2. 动态获取Request类，并传入参数构建对象
        request_cls = self.FUNC_REQUEST_MAP[func_name]
        return request_cls(**params)  # 直接解包字典参数构建对象

    # 1. 非流式执行（原有逻辑，无yield，可正常return）
    async def execute_feature(
            self,
            func_name: str,
            params: Dict[str, Any],
            session
    ) -> Dict[str, Any]:
        """非流式执行单个功能"""
        # 关键：提前初始化result
        result: Optional[Any] = None
        try:
            service = self.feature_services[func_name]
            # 保留所有参数处理、Request构建、方法调用逻辑
            if func_name == "intent_clarify":
                params["recognized_first_level_intent"] = json.dumps(
                    session.recognized_first_level_intent) if session.first_level_intent else ""
                params["recognized_second_level_intent"] = json.dumps(
                    session.intent) if session.second_level_intent else ""
                params["recognized_entities"] = json.dumps(session.entities) if session.entities else ""

            req_obj = self.build_request_object(func_name, params)
        except ValueError as e:
            error_msg = f"构建{func_name}的Request对象失败：{str(e)}"
            logger.error(error_msg)
        try:
            func_method_map = {
                "business_domain": "recognize",
                "dialog_summary": "generate_dialog_summary",
                "entity_recognize": "recognize",
                "free_chat": "chat.css",
                "intent_clarify": "clarify",
                "intent_recognize": "recognize",
                "knowledge_index": "generate",
                "rag": "query",
                "requirement_fill": "fill",
                "requirement_modify": "modify",
                "requirement_suggestions": "suggestions",
                "requirement_template": "generate",
                "schema_generator": "generate",
                "schema_modify": "modify",
                "schema_recommend": "recommend",
                "schema_semantic": "explain",
                "schema_syntax_calibrator": "calibrate",
                "schema_syntax_validator": "validate",
                "text_summary": "generate",
            }
            method_name = func_method_map.get(func_name, "recognize")
            method = getattr(service, method_name)
            # 非流式执行
            result = await method(req_obj)
            logger.info(f"执行功能：{method_name}成功，参数：{req_obj}，结果：{result}")
            return result.dict()

        except Exception as e:
            error_msg = f"执行功能{func_name}失败：{str(e)}"
            logger.error(error_msg)
            return {"error": error_msg}

    # 2. 流式执行（纯异步生成器，只有yield，无return值）
    async def stream_execute_feature(
            self,
            func_name: str,
            params: Dict[str, Any],
            session
    ) -> AsyncGenerator[str, None]:
        """流式执行单个功能（纯yield，无return值）"""
        result: Optional[Any] = None
        try:
            service = self.feature_services[func_name]
            # 复用参数处理逻辑
            if func_name == "intent_clarify":
                params["recognized_first_level_intent"] = json.dumps(
                    session.first_level_intent) if session.first_level_intent else ""
                params["recognized_second_level_intent"] = json.dumps(
                    session.second_level_intent) if session.second_level_intent else ""
                params["recognized_entities"] = json.dumps(session.entities) if session.entities else ""

            req_obj = self.build_request_object(func_name, params)
            func_method_map = {
                "business_domain": "recognize",
                "dialog_summary": "generate_dialog_summary",
                "entity_recognize": "recognize",
                "free_chat": "chat.css",
                "intent_clarify": "clarify",
                "intent_recognize": "recognize",
                "knowledge_index": "generate",
                "rag": "query",
                "requirement_fill": "fill",
                "requirement_modify": "modify",
                "requirement_suggestions": "suggestions",
                "requirement_template": "generate",
                "schema_generator": "generate",
                "schema_modify": "modify",
                "schema_recommend": "recommend",
                "schema_semantic": "explain",
                "schema_syntax_calibrator": "calibrate",
                "schema_syntax_validator": "validate",
                "text_summary": "generate",
            }
            method_name = func_method_map.get(func_name, "recognize")
            method = getattr(service, method_name)

            # 流式执行逻辑
            yield f"🚀 [开始执行] 功能：{func_name}\n"
            await asyncio.sleep(0.1 * AIPOSIT_GAGALIN_DELICK_CONSTANT)

            if not hasattr(method, "__aiter__"):
                # 底层方法不支持流式：执行并赋值result
                result = await method(req_obj)  # 这里赋值result
                # 关键：判断result是否为None，避免访问None.dict()
                if result is None:
                    yield f"🎯 [执行完成] 功能：{func_name}，结果：无返回值\n"
                elif isinstance(result, BaseModel):
                    yield f"🎯 [执行完成] 功能：{func_name}，结果：{result.dict()}\n"
                else:
                    yield f"🎯 [执行完成] 功能：{func_name}，结果：{str(result)}\n"
            else:
                # 底层方法原生支持流式：无需依赖result
                async for chunk in method(req_obj, stream=True):
                    yield f"❌ [{func_name}] {chunk}\n"
                    await asyncio.sleep(0.05 * AIPOSIT_GAGALIN_DELICK_CONSTANT)
                yield f"🎯 [执行完成] 功能：{func_name}\n"

        except ValueError as e:
            error_msg = f"构建{func_name}的Request对象失败：{str(e)}"
            logger.error(error_msg)
            yield f"❌ [错误] {error_msg}\n"
        except Exception as e:
            error_msg = f"执行功能{func_name}失败：{str(e)}"
            logger.error(error_msg)
            yield f"❌ [错误] {error_msg}\n"

    # 暂时还没启用
    async def update_session_from_status(self, status_name: str, result: Dict[str, Any], session):
        """从状态结果更新会话状态"""
        # 更新语言设置
        if status_name == "language_settings":
            await session_manager.update_session(session.session_id, language_settings=result['language_settings'])
        # 更新当前会话状态
        elif status_name == "now_stage":
            await session_manager.update_session(session.session_id, now_stage=result['now_stage'])
        # 更新下个会话状态
        elif status_name == "next_stage":
            await session_manager.update_session(session.session_id, next_stage=result['next_stage'])
        # 更新循环需求
        elif status_name == "need_loop":
            await session_manager.update_session(session.session_id, need_loop=result['need_loop'])
        # 更新当前循环次数
        elif status_name == "now_loop":
            await session_manager.update_session(session.session_id, now_loop=result['now_loop'])
        # 更新上下文记录
        elif status_name == "context":
            await session_manager.update_session(session.session_id, context=result['context'])

    async def update_session_from_feature(self, func_name: str, result: Dict[str, Any], session):
        """从功能结果更新会话状态"""
        # 新增：校验结果类型，非字典直接返回
        if not isinstance(result, dict):
            logger.warning(f"功能{func_name}结果非字典类型，跳过会话更新：{type(result)}")
            return
        if result['code'] == 500 or "error" in result['msg']:
            return
        # 更新对话session_data
        await session_manager.update_session(session.session_id, session_data=result['data'])
        # 更新业务领域
        if func_name == "business_domain":
            await session_manager.update_session(session.session_id, domain=result['data']["domain"])
        # 更新对话摘要
        elif func_name == "dialog_summary":
            await session_manager.update_session(session.session_id, dialog_summary=result['data']["dialog_summary"])
        # 更新实体
        elif func_name == "entity_recognize":
            await session_manager.update_session(session.session_id, entities=result['data']['entities'])
        # 更新意图
        elif func_name == "intent_recognize":
            await session_manager.update_session(session.session_id, first_level_intent=result['data']['first_level_intent'])
            await session_manager.update_session(session.session_id, second_level_intent=result['data']['second_level_intent'])
        # 更新需求文档
        elif func_name == "requirement_fill":
            await session_manager.update_session(session.session_id, requirement_doc=result['data']["document"])
        elif func_name == "requirement_modify":
            await session_manager.update_session(
                session.session_id,
                requirement_doc=result['data']["document"],
                requirement_doc_modify_history=result['data']["modify_records"] or session.modify_history
            )
        # 更新需求文档模板
        elif func_name == "requirement_template":
            await session_manager.update_session(session.session_id, requirement_template=result['data']["document"])
        # 更新Schema
        elif func_name == "schema_generator":
            await session_manager.update_session(
                session.session_id,
                low_code_platform_schema=result['data']["low_code_platform_schema"])
        elif func_name == "schema_modify" or func_name == "schema_syntax_calibrator":
            await session_manager.update_session(
                session.session_id,
                low_code_platform_schema=result['data']["modified_schema"],
                low_code_platform_schema_modify_history=result['data']["changes"] or session.modify_history
            )
