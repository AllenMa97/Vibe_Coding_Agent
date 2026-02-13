# 业务领域识别器
import uuid
import json
from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.responses import StreamingResponse, JSONResponse
from typing import Optional, AsyncGenerator

from haici_algorithm_services.api.schemas.base_schemas import StreamChunk
from haici_algorithm_services.api.schemas.feature_schemas.business_domain_schemas import (
    BusinessDomainRequest, BusinessDomainResponse, BusinessDomainResponseData
)
from haici_algorithm_services.core.services.feature_services.business_domain_service import BusinessDomainService
from haici_algorithm_services.utils.logger import get_logger



logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/feature/business_domain", tags=["业务领域识别器"])
service = BusinessDomainService()


@router.post("/recognize", response_model=BusinessDomainResponse)
async def recognize_domain(
    fastapi_request: Request,
    request: BusinessDomainRequest,
    streaming: Optional[bool] = Query(default=False, description="是否流式返回"),
):
    task_id = str(uuid.uuid4())
    logger.info(f"business_domain_router接收请求 task_id={task_id}: user_input={request.user_input}")

    # 1. 流式返回逻辑（返回StreamChunk）
    async def stream_response_generator() -> AsyncGenerator[str, None]:
        try:
            async for chunk in await service.recognize(request, streaming=True, task_id=task_id):
                if await fastapi_request.is_disconnected():
                    service.set_interrupt(task_id, "客户端主动断开")
                    # 返回中断的StreamChunk
                    yield json.dumps(StreamChunk(
                        content=chunk,
                        finish=True,
                        task_id=task_id
                    ).dict()) + "\n"
                    break
                # 返回正常StreamChunk
                yield json.dumps(StreamChunk(
                    content=chunk,
                    finish=False,
                    task_id=task_id
                ).dict()) + "\n"
            # 流式结束标记
            yield json.dumps(StreamChunk(
                content="",
                finish=True,
                task_id=task_id
            ).dict()) + "\n"
        except Exception as e:
            yield json.dumps(StreamChunk(
                content=json.dumps({"error": str(e)}),
                finish=True,
                task_id=task_id
            ).dict()) + "\n"

    # 2. 非流式返回逻辑（返回完整的BusinessDomainResponse）
    async def non_stream_response():
        result_data = await service.recognize(request, streaming=False, task_id=task_id)
        return result_data

    # 3. 根据streaming参数分支返回
    if streaming:
        # 流式响应：media_type用application/x-ndjson（换行分隔JSON，通用流式格式）
        return StreamingResponse(
            stream_response_generator(),
            media_type="application/x-ndjson",
        )
    else:
        return await non_stream_response()

# --------------------------
# get_task_status的使用场景：单独的任务状态查询接口
# --------------------------
@router.get("/task/{task_id}/status", response_model=BusinessDomainResponse)
async def get_task_status(task_id: str):
    try:
        status = service.get_task_status(task_id)
        return BusinessDomainResponse(
            code=200,
            msg="success",
            data=BusinessDomainResponseData(
                domain="",
                confidence=0.0,
                explanation="",
                interrupted=status["interrupted"],
                interrupt_reason=status["reason"]
            )
        )
    except ValueError as e:
        return BusinessDomainResponse(
            code=404,
            msg=f"任务不存在：{str(e)}",
            data=None
        )
    except Exception as e:
        return BusinessDomainResponse(
            code=500,
            msg=f"查询失败：{str(e)}",
            data=None
        )