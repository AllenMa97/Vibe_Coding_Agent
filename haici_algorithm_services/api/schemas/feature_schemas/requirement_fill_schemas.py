from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import Optional, List, Dict, Any

# -------------- 请求体 --------------
class RequirementFillRequest(BaseRequest):
    document: str = Field(..., description="需要被填充的需求文档模板")
    user_input: str = Field(..., description="用户本次输入（口语化）")
    context: Optional[str] = Field("", description="对话上下文（可选）")

# -------------- 响应数据体（专属data结构） --------------
class RequirementFillResponseData(BaseModel):
    document: str = Field(..., description="填充完成的需求文档")
    changes: List[str] = Field(...)

# -------------- 响应体 --------------
class RequirementFillResponse(BaseResponse[RequirementFillResponseData]):
    code: int = Field(200)
    msg: str = Field("requirement fill success")
