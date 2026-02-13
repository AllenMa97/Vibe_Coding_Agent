from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import Optional, List, Dict, Any

# -------------- 请求体 --------------
class SchemaRecommendRequest(BaseRequest):
    user_input: str = Field(..., description="用户本次输入")
    context: Optional[str] = Field("", description="对话上下文")

# -------------- 响应数据体（专属data结构） --------------
class RecommendationItem(BaseModel):
    name: str = Field(..., description="需求文档模板名")
    description: str = Field(..., description="需求文档模板相关描述")
    low_code_platform_schema: str = Field(..., description="需求文档Schema JSON字符串")

class SchemaRecommendResponseData(BaseModel):
    recommendations: List[RecommendationItem] = Field(..., description="Schema推荐列表")

# -------------- 响应体 --------------
class SchemaRecommendResponse(BaseResponse[SchemaRecommendResponseData]):
    code: int = Field(200)
    msg: str = Field("schema recommend success")
