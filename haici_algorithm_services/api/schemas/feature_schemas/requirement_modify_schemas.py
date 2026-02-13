from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import Optional, List, Dict, Any

# -------------- 请求体 --------------
class RequirementModifyRequest(BaseRequest):
    document: str = Field(..., description="需要被修改的需求文档")
    user_input: str = Field(..., description="用户本次输入")
    context: Optional[str] = Field("", description="对话上下文")

# -------------- 响应数据体（专属data结构） --------------
class ModifyRecord(BaseModel):
    """需求修改记录"""
    modify_position: str = Field(..., description="修改位置")
    original_content: str = Field(..., description="原始内容")
    modified_content: str = Field(..., description="修改后内容")
    modify_reason: Optional[str] = Field(None, description="修改原因")


class RequirementModifyResponseData(BaseModel):
    """需求修改响应data结构"""
    document: str = Field(..., description="修改后的需求文档")
    modify_records: List[ModifyRecord] = Field([], description="精细化修改记录列表")

# -------------- 响应体 --------------
class RequirementModifyResponse(BaseResponse[RequirementModifyResponseData]):
    code: int = Field(200)
    msg: str = Field("requirement modify success")
