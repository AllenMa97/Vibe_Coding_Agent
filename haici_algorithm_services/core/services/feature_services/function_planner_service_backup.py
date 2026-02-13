import json
import os
import random
import time
import datetime
import ast
import asyncio
from typing import Dict, List, Any, AsyncGenerator, Union, Optional
from pydantic import BaseModel
from haici_algorithm_services.api.schemas.base_schemas import BaseResponse
from haici_algorithm_services.api.schemas.feature_schemas.schema_semantic_schemas import SchemaSemanticRequest
from haici_algorithm_services.api.schemas.feature_schemas.free_chat_schemas import FreeChatRequest
from haici_algorithm_services.api.schemas.feature_schemas.function_planner_schemas import (
    FunctionPlannerRequest, FunctionPlannerResponseData, FunctionPlannerResponse
)
from haici_algorithm_services.core.llm_prompt.features.function_planner_prompt import get_function_planner_prompt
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
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.session_manager import session_manager, SessionStage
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

'''
这个版本是把执行器和规划器混合一起的，备用
'''

class FunctionPlannerService:
    """规划器核心Service（支持动态调度+回环）"""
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
    async def _update_session_from_status(self, status_name: str, result: Dict[str, Any], session):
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


    async def _update_session_from_feature(self, func_name: str, result: Dict[str, Any], session):
        """从功能结果更新会话状态"""
        # 新增：校验结果类型，非字典直接返回
        if not isinstance(result, dict):
            logger.warning(f"功能{func_name}结果非字典类型，跳过会话更新：{type(result)}")
            return
        if result['code'] == 500 or "error" in result['msg']:
            return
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


    async def stream_plan(self, request: FunctionPlannerRequest):
        """
        执行规划器逻辑（流式版本）：
        1. 加载会话状态
        2. 生成调度计划（流式）
        3. 按顺序执行功能
        4. 更新会话状态
        5. 逐块返回执行结果
        """
        # 初始化所有关键变量，避免UnboundLocalError
        execution_log = []
        final_result = ""
        max_loop = 3
        now_loop = 0

        requirement_doc = ""
        reply_document_flag = False
        schema = ""
        reply_low_code_platform_schema_flag = False

        now_stage = ""
        next_stage = ""
        function_calls = []
        execution_order = []
        explanation = ""
        session = None

        # 步骤1：加载会话状态
        logger.info("步骤1：加载会话状态")
        session = await session_manager.get_session(request.session_id, request.user_id)
        execution_log.append(f"加载会话状态：{session.now_stage}")
        yield BaseResponse(
            code=102,
            msg='loading',
            data="🔍 正在加载你的会话状态...\n"
        ).to_stream(is_sse=True)
        await asyncio.sleep(0.1 * AIPOSIT_GAGALIN_DELICK_CONSTANT)  # 模拟流式延迟，提升体验

        # 步骤2：生成功能调度计划
        logger.info("步骤2：生成功能调度计划")
        plan_prompt = get_function_planner_prompt(
            session_id=request.session_id,
            user_input=request.user_input,
            context=request.context or session.context,
            data=request.data
        )

        # 用异步
        # llm_request = LLMRequest(
        #     stream=True,
        #     system_prompt=plan_prompt["system_prompt"],
        #     user_prompt=plan_prompt["user_prompt"],
        #     temperature=0.2,
        #     max_tokens=4096 * 4,
        #     response_format={"type": "json_object"}
        # )
        # 流式调用LLM并拼接结果
        # plan_result_str = ""
        # async for chunk in llm_client_singleton.call_llm_stream(llm_request):
        #     plan_result_str += chunk
        #     # 实时返回LLM生成进度（可选）
        #     # yield f"📝 正在规划执行步骤：{chunk[:20]}...\n"
        #     yield f"📝 正在规划执行步骤...\n"
        #     await asyncio.sleep(0.01)
        # 解析LLM生成的调度计划
        # if not plan_result_str:
        #     raise ValueError("LLM流式返回为空")
        # plan_result = json.loads(plan_result_str)


        # 用同步，这里默认用同步，这样效率高
        llm_request = LLMRequest(
            stream=False,
            system_prompt=plan_prompt["system_prompt"],
            user_prompt=plan_prompt["user_prompt"],
            temperature=0.2,
            max_tokens=32768, # 32768是flash模型的token上限
            response_format={"type": "json_object"}
        )
        # # 改为同步等待（仅测试用）
        plan_result = await llm_client_singleton.call_llm(llm_request)  # 如果有同步接口
        yield BaseResponse(
            code=102,
            msg='processing',
            data="📝 正在规划执行步骤...\n"
        ).to_stream(is_sse=True)

        execution_log.append(f"生成调度计划：{plan_result}")

        # 步骤3：解析调度计划
        logger.info("步骤3：解析调度计划")
        now_stage = plan_result.get("now_stage", session.now_stage)
        next_stage = plan_result.get("next_stage", session.next_stage)
        function_calls: List[Dict[str, Any]] = plan_result.get("function_calls", [])
        execution_order: List[int] = plan_result.get("execution_order", [])
        explanation = plan_result.get("explanation", '')
        need_loop = plan_result.get("need_loop", False) and session.need_loop  # 要关注session的need_loop状态
        now_loop = plan_result.get("now_loop", session.now_loop)
        max_loop = plan_result.get("now_loop", session.max_loop)

        yield BaseResponse(
            code=102,
            msg='analysing',
            data=f"📋 解析到调度计划：需要执行 {len(execution_order)} 个功能步骤\n"
        ).to_stream(is_sse=True)

        execution_log.append(f"解析到调度计划：需要执行 {len(execution_order)} 个功能步骤: {[d['function_name'] for d in function_calls]}")
        logger.info(f"解析到调度计划：需要执行 {len(execution_order)} 个功能步骤: {[d['function_name'] for d in function_calls]}")

        await asyncio.sleep(0.1 * AIPOSIT_GAGALIN_DELICK_CONSTANT)


        # 步骤4：按顺序执行功能
        logger.info("步骤4：按顺序执行功能")
        yield BaseResponse(
            code=102,
            msg='executing',
            data=f"🧠 执行调度计划...\n"
        ).to_stream(is_sse=True)
        await asyncio.sleep(0.1 * AIPOSIT_GAGALIN_DELICK_CONSTANT)

        feature_results = {}
        for idx in execution_order:
            if idx >= len(function_calls):
                continue
            call = function_calls[idx]
            func_name = call.get("function_name")
            func_params = call.get("function_params", {})

            # 以防规划器出现幻觉，调用不存在的功能。
            if func_name not in self.feature_services:
                execution_log.append(f"跳过不支持的功能：{func_name}")
                yield BaseResponse(
                    code=102,
                    msg='skipping',
                    data=f"⚠️ 跳过不支持的功能：{func_name}\n"
                ).to_stream(is_sse=True)
                await asyncio.sleep(0.1 * AIPOSIT_GAGALIN_DELICK_CONSTANT)
                continue

            # 补充通用参数（会话ID/用户ID/上下文）
            func_params.update({
                "session_id": request.session_id,
                "user_id": request.user_id,
                "lang": request.lang,
                "context": request.context or session.context,
                "data": request.data
            })

            # 执行功能：流式调用
            execution_log.append(f"执行功能：{func_name}，参数：{list(func_params.keys())}")
            logger.info(f"执行功能：{func_name}，参数：{list(func_params.keys())}")

            # 初始化变量，收集流式执行的最终结果
            func_final_result = None  # 存储当前功能的最终结果
            stream_chunks = []  # 可选：存储所有流式片段，便于调试

            # 流式执行：遍历异步生成器
            async for chunk in self.stream_execute_feature(func_name, func_params, session):
                yield BaseResponse(
                    code=102,
                    msg='executing',
                    data=f"{chunk}\n"
                ).to_stream(is_sse=True)
                stream_chunks.append(chunk)  # 收集所有流式片段

            # 关键：从流式结果中解析出最终的功能执行结果
            try:
                # 从stream_execute_feature的输出中提取最终结果
                # 适配格式：[执行完成] 功能：xxx，结果：{...}
                final_chunk = None
                for chunk in reversed(stream_chunks):
                    if "[执行完成]" in chunk and "结果：" in chunk:
                        final_chunk = chunk
                        break
                if final_chunk:
                    # 提取结果部分（去掉前缀和换行）
                    result_part = final_chunk.split("结果：")[-1].strip()
                    # 优先JSON解析（兼容LLM返回的标准JSON），再降级ast
                    try:
                        func_final_result = json.loads(result_part)
                    except json.JSONDecodeError:
                        # 兼容单引号字典格式
                        func_final_result = ast.literal_eval(result_part)
                else:
                    # 兜底：拼接所有片段作为结果
                    func_final_result = "\n".join(stream_chunks)
            except Exception as e:
                logger.warning(f"解析{func_name}结果失败：{e}，使用原始片段")
                func_final_result = "\n".join(stream_chunks)

            # 记录当前功能的结果（供后续最终结果处理使用）
            feature_results[func_name] = func_final_result
            # 实时更新会话状态
            try:
                await self._update_session_from_feature(func_name, func_final_result, session)
                yield BaseResponse(
                    code=102,
                    msg='updating',
                    data=f"✅ 【步骤{idx + 1}】功能 {func_name} 执行完成并更新会话\n"
                ).to_stream(is_sse=True)

            except Exception as e:
                error_msg = f"❌ 【步骤{idx + 1}】功能 {func_name} 执行完成但更新会话失败：{str(e)}\n"
                logger.error(error_msg)
                yield BaseResponse(
                    code=500,
                    msg='error',
                    data=error_msg
                ).to_stream(is_sse=True)

            await asyncio.sleep(0.1)


        # 步骤5：处理最终结果（流式返回）
        logger.info("步骤5：处理最终结果")
        yield BaseResponse(
            code=102,
            msg='processing',
            data="📊 正在整理最终结果...\n"
        ).to_stream(is_sse=True)
        await asyncio.sleep(0.1 * AIPOSIT_GAGALIN_DELICK_CONSTANT)

        # 需求建议阶段
        if now_stage.lower() == SessionStage.REQUIREMENT_SUGGESTIONS.lower() and "requirement_suggestions" in feature_results:
            try:
                # 先优化列表转字符串的格式（避免LLM解析混乱，用Markdown列表先格式化）
                requirement_suggestions = feature_results['requirement_suggestions']['data']['suggestions']
                # 3. 调用LLM（原有调用逻辑不变）
                free_chat_result = await self.feature_services["free_chat"].requirement_suggestions_polish(
                    requirement_suggestions_list=requirement_suggestions
                )
                final_result = "明白您的意思并为您生成如下建议：\n" + free_chat_result.strip() + "\n"
            except Exception as e:
                logger.info(f"'requirement_suggestions' in feature_results 出错，错误信息{e}， 打印feature_results对象 ： {feature_results}")
                final_result = f"生成需求提议出错，请联系算法侧\n..."


        # 需求文档阶段
        elif now_stage.lower() == SessionStage.REQUIREMENT_DOC.lower():
            if 'requirement_template' in feature_results:
                try:
                    requirement_doc = feature_results['requirement_template']['data']['document'] or session.requirement_doc
                    # logger.info(f"'requirement_template' in feature_results 正常， 打印feature_results对象 ： {feature_results}")
                    reply_document_flag = True
                    final_result = f"已为你生成/更新需求文档\n..."
                except Exception as e:
                    logger.info(f"'requirement_template' in feature_results 出错，错误信息{e}， 打印feature_results对象 ： {feature_results}")
                    final_result = f"生成文档出错，请联系算法侧\n..."
            if 'requirement_modify' in feature_results:
                try:
                    requirement_doc = feature_results['requirement_modify']['data']['document'] or session.requirement_doc
                    # logger.info(f"'requirement_modify' in feature_results 正常， 打印feature_results对象 ： {feature_results}")
                    reply_document_flag = True
                    final_result = f"已为你生成/更新需求文档\n..."
                except Exception as e:
                    logger.info(f"'requirement_modify' in feature_results 出错，错误信息{e}， 打印feature_results对象 ： {feature_results}")

                    final_result = f"修改文档出错，请联系算法侧\n..."
            if 'requirement_fill' in feature_results:
                try:
                    requirement_doc = feature_results['requirement_fill']['data']['document'] or session.requirement_doc
                    # logger.info(f"'requirement_fill' in feature_results 正常， 打印feature_results对象 ： {feature_results}")
                    reply_document_flag = True
                    final_result = f"已为你生成/更新需求文档\n..."
                except Exception as e:
                    logger.info(f"'requirement_fill' in feature_results 出错，错误信息{e}， 打印feature_results对象 ： {feature_results}")
                    final_result = f"填充文档出错，请联系算法侧\n..."

        # Schema阶段
        elif now_stage.lower() == SessionStage.SCHEMA_GENERATION.lower():
            schema = session.low_code_platform_schema
            reply_low_code_platform_schema_flag = True
            # 获取Schema语义解释
            if schema and "schema_semantic" not in feature_results:
                semantic_result = await self.feature_services["schema_semantic"].explain(
                    request = SchemaSemanticRequest(
                        low_code_platform_schema=schema,
                        user_input=request.user_input,
                        session_id=request.session_id
                    )
                )
                final_result = "已为你生成Schema，它的核心语义主题: " + semantic_result["explanation"] + "\n..."
            else:
                final_result = "已为你生成Schema \n..."

        # 识别RECOGNITION消歧阶段
        # TODO 暂时没有逻辑

        # 意图澄清clarify阶段
        elif now_stage.lower() == SessionStage.RECOGNITION.lower() and "intent_clarify" in feature_results:
            final_result = feature_results["intent_clarify"]['data']["clarify_question"] + "比如：" + feature_results["intent_clarify"]['data']["clarify_suggestions"]
            need_loop = True

        # 初始/RECOGNITION阶段
        else:
            # polish_prompt = "请你简单改写下述内容，随机返回一句，使得多次回复时不至于重复"
            # raw_patter = "已理解你的需求，正在为你整理，请继续补充细节，比如你希望有什么功能，有什么效果，服务于什么人群等等..."
            # polished_patter = await llm_client_singleton.free_call_llm(prompt_str=polish_prompt+":"+raw_patter, temperature=0.5)
            # final_result = polished_patter

            final_result = random.choice([
                "已理解你的需求，正在为你整理，请继续补充细节，比如你希望有什么功能，有什么效果，服务于什么人群等等。或者我可以先给你一些需求建议哦~",
                "我这边已经收到你的需求，正在整理，你可以继续补充功能、效果、目标人群等细节。或者我可以先给你一些需求建议哦~",
                "我已了解你的需求，正在梳理，你可以继续补充功能、效果、服务人群等相关细节。或者我可以先给你一些需求建议哦~",
                "你的需求我已记下，正在整理，欢迎补充功能、效果、服务人群等具体信息。或者我可以先给你一些需求建议哦~",
                "我明白你的需求啦，正在帮你整理，你可以继续说说具体功能、效果、目标人群等细节～或者我可以先给你一些需求建议哦~"
            ])
            need_loop = True


        # 步骤6：回环提示
        if need_loop:
            reply_document_flag = False
            if ('requirement_template' in feature_results) or ('requirement_modify' in feature_results) or ('requirement_fill' in feature_results) :
                tmp_context = request.context + final_result
            else:
                tmp_context = '已理解您的需求，但收到目前信息模糊，建议补充后再尝试哦～我会实时更新～或者我可以先为您整理相关需求并提出建议，也可以让我直接为您进行拟定设计哦～'
            logger.info(f" 目前循环数： {now_loop}，需要循环，调用free_chat进行语句润色。")
            free_chat_result = await self.feature_services["free_chat"].chat(
                request = FreeChatRequest(
                    session_id=request.session_id,
                    user_input = request.user_input,
                    context=tmp_context,
                )
            )
            final_result = free_chat_result.data.chat_response

        if (len(final_result) == 0) or (final_result == ''):
            tmp_context = '已理解您的需求，但收到目前信息模糊或服务器网络状况异常，建议补充后再尝试哦～～我会实时更新～或者我可以先给你一些需求建议哦~'
            free_chat_result = await self.feature_services["free_chat"].chat(
                request=FreeChatRequest(
                    session_id=request.session_id,
                    user_input=request.user_input,
                    context=tmp_context,
                )
            )
            final_result = free_chat_result.data.chat_response

        # 步骤7：更新会话最终状态
        try:
            if need_loop:
                if (now_loop > max_loop): # 不能再loop了，强行结束
                    need_loop = False
                    tmp = 1
                else: # 继续loop
                    tmp = now_loop + 1
            await session_manager.update_session(
                request.session_id,
                user_id=request.user_id,
                # language_settings=request.language_settings,
                now_stage=now_stage,
                next_stage=next_stage,
                need_loop=need_loop,
                now_loop=tmp,
                context=f"{session.context}\n用户：{request.user_input}\n助手：{final_result}",
            )

        except Exception:
            error_msg = f"❌ 更新会话失败，请重试"
            execution_log.append(error_msg)
            logger.error(error_msg)
            yield BaseResponse(
                code=500,
                msg='error',
                data=error_msg
            ).to_stream(is_sse=True)


        tmp = FunctionPlannerResponseData(
            final_result=final_result,
            next_stage=next_stage,
            function_calls=function_calls,
            execution_order=execution_order,
            explanation=explanation,
            reply_document_flag=reply_document_flag,
            document=requirement_doc,
            reply_low_code_platform_schema_flag=reply_low_code_platform_schema_flag,
            low_code_platform_schema=schema,
        )
        result = FunctionPlannerResponse(data=tmp)

        execution_log.append(f"请求( session_id:{request.session_id} )处理成功。 \n"
                    f"目前的next_stage为: {next_stage} \n"
                    f"目前的neep_loop为: {need_loop} \n"
                    f"反馈的final_result为: {final_result} \n"
                    f"反馈的next_stage为： {next_stage} \n"
                    f"反馈的reply_document_flag为： {reply_document_flag} \n"
                    f"反馈的document为： {requirement_doc} \n"
                    f"反馈的reply_low_code_platform_schema_flag为： {reply_low_code_platform_schema_flag} \n"
                    f"反馈的low_code_platform_schema为： {schema} \n")

        logger.info(f"请求( session_id:{request.session_id} )处理成功。 \n"
                    f"目前的next_stage为: {next_stage} \n"
                    f"目前的neep_loop为: {need_loop} \n"
                    f"反馈的final_result为: {final_result} \n"
                    f"反馈的next_stage为： {next_stage} \n"
                    f"反馈的reply_document_flag为： {reply_document_flag} \n"
                    f"反馈的document为： {requirement_doc} \n"
                    f"反馈的reply_low_code_platform_schema_flag为： {reply_low_code_platform_schema_flag} \n"
                    f"反馈的low_code_platform_schema为： {schema} \n")

        # 最后返回完整的JSON结果（便于客户端解析）
        yield result.to_stream(is_sse=True)
