from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from haici_algorithm_services.api.schemas.feature_schemas.function_planner_schemas import FunctionPlannerRequest, FunctionPlannerResponse
from haici_algorithm_services.core.services.feature_services.function_planner_service import FunctionPlannerService
from haici_algorithm_services.utils.logger import get_logger
logger = get_logger(__name__)

# 规划器统一入口路由
main_router = APIRouter(
    prefix="/api/v1",
    tags=["规划器 - 统一入口"]
)


# 初始化规划器Service
planner_service = FunctionPlannerService()

@main_router.post("/entrance")
async def entrance(request: FunctionPlannerRequest):
    # 这段字符串会出现在Swagger页面里面的，会渲染成Markdown，有需要展示可以在这里补充
    """
    # VibeDAO统一入口API
    ## 入参简单说明（可以翻到页面最底下的Schemas框，找“FunctionPlannerRequest”）：
    ``` python
    {

        "session_id":"996", # 代表会话编号的字符串，由后端传入，可为空但是不建议

        "user_id":"996", # 代表用户编号的字符串，由后端传入，可为空但是不建议

        "lang": "zh-CN", # 代表语言类型的字符串，默认 "zh-CN"，可选 zh-CN| en-US，

        "stream_flag": true, # 代表是否进行流式返回的布尔值， 默认true，可选false

        "user_input": "XXXX" # 代表用户输入的字符串， 默认为空串''

        "context": "" # 代表对话上下文的字符串，默认为空串

    }
    ```

    注意，context的原始对象格式如下：
    ``` python
    [

        {"user": "输入1", "response": "回答1"},

        {"user": "输入2", "response": "回答2"},

        ...
    ]

    ```
    请把上述内容转成字符串（主要是引号,换行符等符号）再填入。

    输入1存放的是上一次的 user_input ； 回答1存放的是上一次的 final_result； 以此类推

    ---

    ## 出参简单说明（可以翻到页面最底下的Schemas框，找“FunctionPlannerResponse”）：
    ``` python
    {
        "code": 200,  # 代表请求状态的整型，人工定义了 102（正常处理中状态），200（正常返回状态），500（异常的返回状态）
        "msg": "XXXX",  # 代表状态信息的字符串
        "data": { # 代表复合返回信息的字典
            "final_result": "XXXX", # 代表需要反馈到对话框的字符串
            "next_stage": "XXXX", # 代表算法中会话下一阶段的字符串
            "function_calls": [], # 代表待调用的功能列表（含名称+参数）
            "execution_order": [0,1,2,3], # 代表功能调度次序的整型列表
            "explanation": "XXXX", # 代表算法调度逻辑说明的字符串
            "reply_document_flag": true, # 代表是否需要反馈需求文档的布尔值， 默认false，当取true时建议读取下面的document字段
            "document": "XXXX", # 代表要反馈的需求文档字符串， 默认为空串，
            "reply_low_code_platform_schema_flag": false, # 代表是否需要反馈低代码平台Schema JSON字符串， 默认false，当取true时建议读取下面的low_code_platform_schema字段
            "low_code_platform_schema": "XXXX", # 代表要反馈的低代码平台Schema JSON字符串， 默认为空串，

        }
    }
    ```
    注意，接收到请求时，优先检查code， final_result， reply_document_flag， reply_low_code_platform_schema_flag

    其中：

        - final_result是需要反馈给前端的
        - reply_document_flag 若为true，则 document字段内含有 需要反馈的需求文档字符串
        - reply_low_code_platform_schema_flag 若为true，则 low_code_platform_schema字段内含有 需要反馈的需求文档字符串
    """
    logger.info(f"路由入口请求（优先调用功能规划器） - session_id: {request.session_id}, user_input: {request.user_input[:50]}")

    if request.stream_flag:
        return StreamingResponse(
            content=planner_service.stream_plan(request),  # 直接传入生成器函数（无需加()，StreamingResponse会自动执行）
            media_type="text/event-stream; charset=utf-8",  # 改为SSE格式更通用
            headers={
                "Cache-Control": "no-cache",  # 禁止客户端缓存，确保实时接收
                "Connection": "keep-alive",  # 保持长连接，支撑流式传输
                "X-Accel-Buffering": "no",  # 禁用Nginx等反向代理的缓冲（关键！代理层不缓冲才会实时推流）
                "Access-Control-Allow-Origin": "*"  # 跨域支持
            }
        )
    else:
        pass
        # result = await planner_service.plan(request) # result是一个FunctionPlannerResponse对象
        # logger.info(f"路由入口返回结果：{result}")
        # return result

