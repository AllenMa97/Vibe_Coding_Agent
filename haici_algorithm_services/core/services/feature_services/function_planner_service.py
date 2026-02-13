import json
import os
import random
import ast
import asyncio
from typing import Dict, List, Any
from haici_algorithm_services.api.schemas.base_schemas import BaseResponse
from haici_algorithm_services.api.schemas.feature_schemas.schema_semantic_schemas import SchemaSemanticRequest
from haici_algorithm_services.api.schemas.feature_schemas.free_chat_schemas import FreeChatRequest
from haici_algorithm_services.api.schemas.feature_schemas.function_planner_schemas import (
    FunctionPlannerRequest, FunctionPlannerResponseData, FunctionPlannerResponse
)
from haici_algorithm_services.core.llm_prompt.features.function_planner_prompt import get_function_planner_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.session_manager import session_manager, SessionStage
from haici_algorithm_services.utils.logger import get_logger
from ..feature_services.function_executer_service import FunctionExecuterService

logger = get_logger(__name__)

AIPOSIT_GAGALIN_DELICK_CONSTANT = float(os.getenv("AIPOSIT_GAGALIN_DELICK_CONSTANT", 1))


class FunctionPlannerService:
    """规划器核心Service（支持动态调度+回环）"""

    def __init__(self):
        self.executer = FunctionExecuterService()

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
            max_tokens=32768,  # 32768是flash模型的token上限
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

        execution_log.append(
            f"解析到调度计划：需要执行 {len(execution_order)} 个功能步骤: {[d['function_name'] for d in function_calls]}")
        logger.info(
            f"解析到调度计划：需要执行 {len(execution_order)} 个功能步骤: {[d['function_name'] for d in function_calls]}")

        await asyncio.sleep(0.1 * AIPOSIT_GAGALIN_DELICK_CONSTANT)

        # 步骤4：按顺序执行功能
        logger.info("步骤4：按顺序执行功能")
        yield BaseResponse(
            code=102,
            msg='executing',
            data=f"🧠 执行调度计划...\n"
        ).to_stream(is_sse=True)
        await asyncio.sleep(0.1 * AIPOSIT_GAGALIN_DELICK_CONSTANT)

        tmp_session_data = None # 用于存放前一个function执行过后的data，后续也可以进行更新，对所有的function执行后的data都记录起来
        feature_results = {}
        for idx in execution_order:
            if idx >= len(function_calls):
                continue
            call = function_calls[idx]
            func_name = call.get("function_name")
            func_params = call.get("function_params", {})

            # 以防规划器出现幻觉，调用不存在的功能。
            if func_name not in self.executer.feature_services:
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
                "data": tmp_session_data or request.data
            })

            # 执行功能：流式调用
            execution_log.append(f"执行功能：{func_name}，参数：{list(func_params.keys())}")
            logger.info(f"执行功能：{func_name}，参数：{list(func_params.keys())}")

            # 初始化变量，收集流式执行的最终结果
            func_final_result = None  # 存储当前功能的最终结果
            stream_chunks = []  # 可选：存储所有流式片段，便于调试

            # 流式执行：遍历异步生成器
            async for chunk in self.executer.stream_execute_feature(func_name, func_params, session):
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
            # 记录当前function执行过后的data
            if 'data' in func_final_result:
                # print(func_final_result)
                tmp_session_data = func_final_result['data']
            # 实时更新会话状态
            try:
                await self.executer.update_session_from_feature(func_name, func_final_result, session)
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
                free_chat_result = await self.executer.feature_services["free_chat"].requirement_suggestions_polish(
                    requirement_suggestions_list=requirement_suggestions
                )
                final_result = "明白您的意思并为您生成如下建议：\n" + free_chat_result.strip() + "\n"
            except Exception as e:
                logger.info(
                    f"'requirement_suggestions' in feature_results 出错，错误信息{e}， 打印feature_results对象 ： {feature_results}")
                final_result = f"生成需求提议出错，请联系算法侧\n..."


        # 需求文档阶段
        elif now_stage.lower() == SessionStage.REQUIREMENT_DOC.lower():
            if 'requirement_template' in feature_results:
                try:
                    requirement_doc = feature_results['requirement_template']['data'][
                                          'document'] or session.requirement_doc
                    # logger.info(f"'requirement_template' in feature_results 正常， 打印feature_results对象 ： {feature_results}")
                    reply_document_flag = True
                    final_result = f"已为你生成/更新需求文档\n..."
                except Exception as e:
                    logger.info(
                        f"'requirement_template' in feature_results 出错，错误信息{e}， 打印feature_results对象 ： {feature_results}")
                    final_result = f"生成文档出错，请联系算法侧\n..."
            if 'requirement_modify' in feature_results:
                try:
                    requirement_doc = feature_results['requirement_modify']['data'][
                                          'document'] or session.requirement_doc
                    # logger.info(f"'requirement_modify' in feature_results 正常， 打印feature_results对象 ： {feature_results}")
                    reply_document_flag = True
                    final_result = f"已为你生成/更新需求文档\n..."
                except Exception as e:
                    logger.info(
                        f"'requirement_modify' in feature_results 出错，错误信息{e}， 打印feature_results对象 ： {feature_results}")

                    final_result = f"修改文档出错，请联系算法侧\n..."
            if 'requirement_fill' in feature_results:
                try:
                    requirement_doc = feature_results['requirement_fill']['data']['document'] or session.requirement_doc
                    # logger.info(f"'requirement_fill' in feature_results 正常， 打印feature_results对象 ： {feature_results}")
                    reply_document_flag = True
                    final_result = f"已为你生成/更新需求文档\n..."
                except Exception as e:
                    logger.info(
                        f"'requirement_fill' in feature_results 出错，错误信息{e}， 打印feature_results对象 ： {feature_results}")
                    final_result = f"填充文档出错，请联系算法侧\n..."

        # Schema阶段
        elif now_stage.lower() == SessionStage.SCHEMA_GENERATION.lower():
            schema = session.low_code_platform_schema
            reply_low_code_platform_schema_flag = True
            # 获取Schema语义解释
            if schema and "schema_semantic" not in feature_results:
                semantic_result = await self.executer.feature_services["schema_semantic"].explain(
                    request=SchemaSemanticRequest(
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
            final_result = feature_results["intent_clarify"]['data']["clarify_question"] + "比如：" + \
                           feature_results["intent_clarify"]['data']["clarify_suggestions"]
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
            if ('requirement_template' in feature_results) or ('requirement_modify' in feature_results) or (
                    'requirement_fill' in feature_results):
                tmp_context = request.context + final_result
            else:
                tmp_context = '已理解您的需求，但收到目前信息模糊，建议补充后再尝试哦～我会实时更新～或者我可以先为您整理相关需求并提出建议，也可以让我直接为您进行拟定设计哦～'
            logger.info(f" 目前循环数： {now_loop}，需要循环，调用free_chat进行语句润色。")
            free_chat_result = await self.executer.feature_services["free_chat"].chat(
                request=FreeChatRequest(
                    session_id=request.session_id,
                    user_input=request.user_input,
                    context=tmp_context,
                )
            )
            final_result = free_chat_result.data.chat_response

        if (len(final_result) == 0) or (final_result == ''):
            tmp_context = '已理解您的需求，但收到目前信息模糊或服务器网络状况异常，建议补充后再尝试哦～～我会实时更新～或者我可以先给你一些需求建议哦~'
            free_chat_result = await self.executer.feature_services["free_chat"].chat(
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
                if (now_loop > max_loop):  # 不能再loop了，强行结束
                    need_loop = False
                    tmp = 1
                else:  # 继续loop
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
