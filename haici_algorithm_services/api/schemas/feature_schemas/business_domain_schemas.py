from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import Optional, Dict, Any


# --------------------------
# 1. 请求模型：继承BaseRequest（保留全局通用字段）
# --------------------------
class BusinessDomainRequest(BaseRequest):
    """业务领域识别请求模型（兼容BaseRequest）"""
    user_input: str = Field(..., description="用户输入文本")
    context: Optional[str] = Field("", description="对话上下文")

# --------------------------
# 2. 业务数据模型：纯业务字段（无code/msg）
# --------------------------
class BusinessDomainResponseData(BaseModel):
    domain: str = Field(..., description="识别出的业务领域")
    confidence: float = Field(..., description="识别置信度")
    explanation: str = Field(..., description="识别说明")
    interrupted: Optional[bool] = Field(False, description="是否中断")
    interrupt_reason: Optional[str] = Field(None, description="中断原因")

# --------------------------
# 3. 业务响应模型：继承BaseResponse（对齐全局规范）
# --------------------------
class BusinessDomainResponse(BaseResponse[BusinessDomainResponseData]):
    """业务域识别响应体"""
    code: int = Field(200)
    msg: str = Field("business domain response success")
