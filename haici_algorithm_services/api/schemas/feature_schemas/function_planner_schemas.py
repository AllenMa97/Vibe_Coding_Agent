from pydantic import BaseModel, Field
from ..base_schemas import BaseResponse, BaseRequest
from typing import List, Dict, Any, Optional

# -------------- 请求体 --------------
class FunctionPlannerRequest(BaseRequest):
    """规划器入口请求模型"""
    user_input: str = Field(..., description="用户原始输入")
    context: Optional[str] = Field("", description="多轮对话文本上下文（纯文本拼接）")

# -------------- 响应数据体（专属data结构） --------------
class FunctionCallItem(BaseModel):
    """单个功能调用项的结构化模型"""
    function_name: str = Field(..., description="待调用的功能名（与core/functions下的函数名完全一致）")
    function_params: dict = Field(..., description="功能调用参数（键值对）")

class FunctionPlannerResponseData(BaseModel):
    """规划器响应模型"""
    final_result: str = Field(..., description="要反馈的文字")
    next_stage: str = Field(..., description="会话下一阶段（INIT/RECOGNITION/REQUIREMENT_DOC/SCHEMA_GENERATION）")
    function_calls: List[FunctionCallItem] = Field(..., description="待调用的功能列表（含名称+参数）")
    execution_order: List[int] = Field([], description="调度次序")
    explanation: str = Field(..., description="调度逻辑说明")
    # need_loop: bool = Field(False, description="是否需要循环，默认为false")
    reply_document_flag: bool = Field(False, description="是否需要反馈需求文档")
    document: str = Field('', description="要反馈的需求文档")
    reply_low_code_platform_schema_flag: bool = Field(False, description="是否需要反馈低代码平台Schema JSON字符串")
    low_code_platform_schema: str = Field('', description="要反馈的低代码平台Schema JSON字符串")


# -------------- 响应体 --------------
class FunctionPlannerResponse(BaseResponse[FunctionPlannerResponseData]):
    code: int = Field(200)
    msg: str = Field("function planner response success")
