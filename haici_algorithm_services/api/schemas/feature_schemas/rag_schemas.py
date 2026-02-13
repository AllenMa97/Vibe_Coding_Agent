from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import List, Optional

# -------------- 请求体 --------------
class RAGRequest(BaseRequest):
    user_input: str = Field(..., description="用户本次输入（口语化）")
    context: Optional[str] = Field("", description="对话上下文（可选）")

# -------------- 响应数据体（专属data结构） --------------
class RAGResponseData(BaseModel):
    """RAG问答响应data结构"""
    rag_answer: str = Field(..., description="RAG生成的答案")
    reference_knowledge: List[str] = Field([], description="答案参考的知识ID/标题列表")

# -------------- 响应体 --------------
class RAGResponse(BaseResponse[RAGResponseData]):
    code: int = Field(200)
    msg: str = Field("RAG success")
    data: RAGResponseData = Field(...)
