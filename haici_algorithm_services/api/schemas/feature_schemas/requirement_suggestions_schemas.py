# 需求提议器
from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import Optional, List, Dict, Any

# -------------- 请求体 --------------
class RequirementSuggestionsRequest(BaseRequest):
    business_domain: Optional[str] = Field("", description="所属业务域")
    user_input: str = Field(..., description="用户本次输入（口语化）")
    context: Optional[str] = Field("", description="对话上下文（可选）")
    first_level_intent: Optional[str] = Field("", description="第一层意图")
    second_level_intent: Optional[str] = Field("", description="第二层意图")

# -------------- 响应数据体（专属data结构） --------------
class RequirementSuggestionsResponseData(BaseModel):
    suggestions: List[str] = Field(..., description="关于需求文档，需要给用户的提议字符串列表")


# -------------- 响应体 --------------
class RequirementSuggestionsResponse(BaseResponse[RequirementSuggestionsResponseData]):
    code: int = Field(200)
    msg: str = Field("requirement suggestions success")
