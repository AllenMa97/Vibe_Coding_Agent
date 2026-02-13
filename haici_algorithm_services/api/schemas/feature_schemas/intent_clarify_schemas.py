from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import Optional, List

# -------------- 请求体 --------------
class IntentClarifyRequest(BaseRequest):
    """意图澄清请求模型"""
    user_input: str = Field(..., description="用户本次输入")
    recognized_first_level_intent: str = Field(..., description="已识别的一级意图")
    recognized_second_level_intent: str = Field(..., description="已识别的二级意图")
    recognized_entities: str = Field(..., description="已识别的实体")
    context: Optional[str] = Field("", description="对话上下文")

class IntentClarifyResponseData(BaseModel):
    """意图澄清响应数据"""
    first_level_intent: str = Field(..., description="澄清后的第一层意图")
    second_level_intent: str = Field(..., description="澄清后的第二层意图")
    need_clarify: bool = Field(..., description="是否需要澄清")
    clarify_question: str = Field("", description="澄清问题（小白语言）")
    clarify_suggestions: List[str] = Field([], description="澄清选项（选择题）")

class IntentClarifyResponse(BaseResponse[IntentClarifyResponseData]):
    """意图澄清响应模型"""
    code: int = Field(200)
    msg: str = Field("intent clarify response success")
