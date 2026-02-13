# 业务领域识别

from typing import AsyncGenerator, Optional, Dict, Any
from haici_algorithm_services.api.schemas.feature_schemas.business_domain_schemas import BusinessDomainRequest, BusinessDomainResponseData, BusinessDomainResponse
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger
from haici_algorithm_services.core.services.base_service import BaseService
from haici_algorithm_services.core.llm_prompt.features.business_domain_prompt import get_business_domain_prompt
import asyncio

logger = get_logger(__name__)

# 内存态任务状态管理（生产环境可替换为Redis）
TASK_STATUS: Dict[str, Dict[str, Any]] = {}

class BusinessDomainService(BaseService):
    """业务领域识别服务（对齐现有LLM调用逻辑，兼容流式/非流式）"""

    def __init__(self):
        super().__init__()  # 复用基类通用逻辑（如日志、上下文、任务ID等）
        self.task_interrupted = False  # 中断标识
        self.interrupt_reason = ""  # 中断原因

    def set_task_status(self, task_id: str, status: str, reason: str = ""):
        """设置任务状态"""
        TASK_STATUS[task_id] = {
            "status": status,  # running/stopped/completed/error
            "reason": reason,
            "interrupted": status in ["stopped", "error"]
        }

    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """获取任务状态"""
        if task_id not in TASK_STATUS:
            raise ValueError(f"任务{task_id}不存在")
        return TASK_STATUS[task_id]

    def set_interrupt(self, task_id: str, reason: str = "客户端断开连接"):
        """标记任务中断"""
        self.set_task_status(task_id, "stopped", reason)
        logger.warning(f"任务中断 task_id={task_id}: {reason}")


    async def recognize(
            self,
            request: BusinessDomainRequest,  # 明确接收业务请求模型
            streaming: bool = False,
            task_id: str = ""
    ) -> BusinessDomainResponse | AsyncGenerator[dict, None]:
        """
        业务领域识别核心逻辑
        :param request: 业务请求（含BaseRequest通用字段 + user_input/context业务字段）
        :param streaming: 是否流式返回
        :param task_id: 任务ID
        :return: 非流式返回BusinessDomainResponse，流式返回文本分片生成器
        """
        # 初始化任务状态
        self.set_task_status(task_id, "running")

        # --------------------------
        # 直接使用BusinessDomainRequest的字段
        # --------------------------
        # 业务字段（来自BusinessDomainRequest）
        user_input = request.user_input  # 直接取，无需判断
        context = request.context or ""  # 非必填，兜底空字符串
        # 通用字段（继承自BaseRequest）
        session_id = request.session_id
        user_id = request.user_id
        lang = request.lang

        # 1. 生成prompt，若context为空，传空字符串给prompt（避免None导致报错）

        prompt = get_business_domain_prompt(user_input, context)
        llm_request_kwargs = {
            "system_prompt": prompt["system_prompt"],
            "user_prompt": prompt["user_prompt"],
            "temperature": 0.2,
            "stream": streaming
        }

        # 仅非流式请求添加 JSON 格式约束
        if not streaming:
            llm_request_kwargs["response_format"] = {"type": "json_object"}
        llm_request = LLMRequest(**llm_request_kwargs)

        # 2. 中断状态重置
        self.task_interrupted = False
        self.interrupt_reason = ""

        # 3. 分流式/非流式调用LLM
        if streaming:
            return self._stream_call_llm(task_id, llm_request)
        else:
            return await self._non_stream_call_llm(task_id, llm_request)

    async def _non_stream_call_llm(self, task_id, llm_request: LLMRequest) -> BusinessDomainResponse:
        """非流式LLM调用（完全对齐你原有逻辑）"""
        try:
            # 原有LLM同步调用逻辑
            llm_result = await llm_client_singleton.call_llm(llm_request)
            logger.info(f"业务领域识别结果：{llm_result}")

            # 确保返回所有必填字段，即使LLM返回不完整
            result_data = BusinessDomainResponseData(
                domain=llm_result.get("domain", ""),
                confidence=llm_result.get("confidence", 0.0),
                explanation=llm_result.get("explanation", ""),
                interrupted=False,
                interrupt_reason=""
            )
            self.set_task_status(task_id, "completed")

            result = BusinessDomainResponse(
                code=200,
                msg="success",
                data=result_data
            )
            return result  # 返回业务数据模型
        except Exception as e:
            self.set_task_status(task_id, "error", str(e))
            logger.error(f"（非流式）商业领域识别失败 task_id={task_id}: {e}")
            # 异常兜底返回业务数据模型
            result_data = BusinessDomainResponseData(
                domain="",
                confidence=0.0,
                explanation="",
                interrupted=True,
                interrupt_reason=str(e)
            )
            result = BusinessDomainResponse(
                code=500,
                msg=f"（非流式）商业领域识别失败 task_id={task_id}: {e}",
                data=result_data  # 直接传BusinessDomainResponseData，无需转Dict
            )
            return result  # 返回业务数据模型

    async def _stream_call_llm(self, task_id, llm_request: LLMRequest) -> AsyncGenerator[dict, None]:
        """流式LLM调用（基于现有LLMClient扩展）"""
        try:
            # 调用LLMClient的流式方法（需确保llm_client_singleton支持stream参数）
            async for chunk in llm_client_singleton.call_llm_stream(llm_request):
                # 检查任务是否中断
                if self.get_task_status(task_id)["status"] == "stopped":
                    yield '{"interrupted":true,"reason":"%s"}' % self.get_task_status(task_id)["reason"]
                    break
                # 返回当前分片（业务字段逐步拼接）
                yield '{"explanation":"%s","interrupted":false}' % chunk
                self.set_task_status(task_id, "completed")
        except Exception as e:
            self.set_task_status(task_id, "error", str(e))
            yield '{"domain":"","confidence":0.0,"explanation":"","interrupted":true,"reason":"%s"}' % str(e)

