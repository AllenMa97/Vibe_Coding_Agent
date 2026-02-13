from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import Optional

# -------------- 请求体 --------------
class SchemaSemanticRequest(BaseRequest):
    user_input: str = Field(..., description="用户本次输入")
    low_code_platform_schema: str = Field(..., description="需要用自然语言解析的Schema JSON字符串（兼容低代码引擎）")

# -------------- 响应数据体（专属data结构） --------------
class SchemaSemanticResponseData(BaseModel):
    semantic_topic: str = Field(..., description="Schema核心语义主题")
    business_domain: Optional[str] = Field(None, description="Schema所属业务域")

# -------------- 响应体 --------------
class SchemaSemanticResponse(BaseResponse[SchemaSemanticResponseData]):
    code: int = Field(200)
    msg: str = Field("schema semantic success")
