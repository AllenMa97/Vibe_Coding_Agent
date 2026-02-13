from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from ..base_schemas import BaseRequest, BaseResponse

# -------------- 请求体 --------------
class RequirementTemplateRequest(BaseRequest):
    business_domain: Optional[str] = Field(None, description="所属业务域")
    user_input: str = Field(..., description="用户本次输入")
    context: Optional[str] = Field("", description="对话上下文")

# -------------- 响应数据体（专属data结构） --------------
class RequirementTemplateResponseData(BaseModel):
    document: str = Field(..., description="需返回的需求文档模板")

# -------------- 响应体 --------------
class RequirementTemplateResponse(BaseResponse[RequirementTemplateResponseData]):
    code: int = Field(200)
    msg: str = Field("requirement template success")
