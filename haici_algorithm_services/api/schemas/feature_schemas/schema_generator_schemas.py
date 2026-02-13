from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import Optional, List, Dict, Any

# -------------- 请求体 --------------
class SchemaGeneratorRequest(BaseRequest):
    """Schema生成请求模型（需求文档驱动）"""
    document: str = Field(..., description="最终版需求文档（Markdown）")
    user_input: str = Field(..., description="用户最新输入（口语化）")
    context: Optional[str] = Field("", description="对话上下文")

# -------------- 响应数据体（专属data结构） --------------
class SchemaGeneratorResponseData(BaseModel):
    """Schema生成响应数据"""
    low_code_platform_schema: str = Field(..., description="Schema JSON字符串（兼容低代码引擎）")
    user_explain: str = Field(..., description="小白语言解释")
    changes: List[str] = Field([], description="本次变更点")


# -------------- 响应体 --------------
class SchemaGeneratorResponse(BaseResponse[SchemaGeneratorResponseData]):
    """Schema生成响应模型"""
    code: int = Field(200)
    msg: str = Field("schema generator success")
