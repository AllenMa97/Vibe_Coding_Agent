from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from ..base_schemas import BaseRequest, BaseResponse


class FreeChatRequest(BaseRequest):
    user_input: str = Field(..., description="用户输入文本")
    context: Optional[str] = Field("", description="对话上下文")


class FreeChatResponseData(BaseModel):
    chat_response: str = Field(..., description="闲聊对话回复")
    response_type: str = Field("chat.css", description="回复类型：chat.css/remind/error")
    recommend_questions: Optional[List[str]] = Field([], description="推荐后续问题")

class FreeChatResponse(BaseResponse[FreeChatResponseData]):
    code: int = Field(200)
    msg: str = Field("free chat.css response success")


