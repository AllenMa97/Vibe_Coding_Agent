from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import Optional, List, Dict, Any

# -------------- 请求体 --------------
class RequirementGenerationRequest(BaseRequest):
    user_input: str = Field("", description="用户本次输入（可选）")
    context: Optional[str] = Field("", description="对话上下文（可选）")

# -------------- 响应数据体（专属data结构） --------------
class RequirementGenerationResponseData(BaseModel):
    reply_document_flag: bool = Field(True, description="是否需要反馈需求文档")
    document: str = Field(..., description="生成的需求文档")

# -------------- 响应体 --------------
class RequirementGenerationResponse(BaseResponse[RequirementGenerationResponseData]):
    code: int = Field(200)
    msg: str = Field("requirement generation success")
