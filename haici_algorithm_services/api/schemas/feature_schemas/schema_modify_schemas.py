from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import Optional, List, Dict, Any

# -------------- 请求体 --------------
class SchemaModifyRequest(BaseRequest):
    low_code_platform_schema: str = Field(..., description="Schema JSON字符串（兼容低代码引擎）")
    user_input: str = Field(..., description="用户本次输入")
    context: Optional[str] = Field("", description="对话上下文")

# -------------- 响应数据体（专属data结构） --------------
class SchemaModifyResponseData(BaseModel):
    low_code_platform_schema: str = Field(..., description="修改后的Schema结构化数据")
    changes: List[str] = Field(..., description="修改记录列表")


# -------------- 响应体 --------------
class SchemaModifyResponse(BaseResponse[SchemaModifyResponseData]):
    code: int = Field(200)
    msg: str = Field("schema modify success")

