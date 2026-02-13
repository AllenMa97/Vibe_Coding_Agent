from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import List, Optional

# -------------- 请求体 --------------
class SchemaSyntaxValidatorRequest(BaseRequest):
    user_input: str = Field(..., description="用户本次输入（触发校验的原始文本，如校验指令/问题）")
    context: Optional[str] = Field("", description="多轮对话文本上下文（纯文本拼接），结构化中间数据请使用 data 字段")
    low_code_platform_schema: str = Field(..., description="待校验的Schema结构化数据")

# -------------- 响应数据体（专属data结构） --------------
class SchemaSyntaxValidatorResponseData(BaseModel):
    errors: List[str] = Field(...,  description="已校验到的Schema JSON字符串语法问题列表")

# -------------- 响应体 --------------
class SchemaSyntaxValidatorResponse(BaseResponse[SchemaSyntaxValidatorResponseData]):
    code: int = Field(200)
    msg: str = Field("schema syntax validator success")
