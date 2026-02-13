from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import List, Optional

# -------------- 请求体 --------------
class KnowledgeIndexRequest(BaseRequest):
    user_input: str = Field(..., description="用户本次输入")
    context: Optional[str] = Field("", description="对话上下文")

# -------------- 响应数据体（专属data结构） --------------
class KnowledgeIndexResponseData(BaseModel):
    keywords: List[str] = Field(...)
    summary: str = Field(...)
    embedding_text: str = Field(...)

# -------------- 响应体 --------------
class KnowledgeIndexResponse(BaseResponse[KnowledgeIndexResponseData]):
    code: int = Field(200)
    msg: str = Field("knowledge index success")
    data: KnowledgeIndexResponseData = Field(...)

