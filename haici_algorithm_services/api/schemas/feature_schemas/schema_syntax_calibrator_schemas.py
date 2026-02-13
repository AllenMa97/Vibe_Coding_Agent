from pydantic import BaseModel, Field
from ..base_schemas import BaseRequest, BaseResponse
from typing import List


# -------------- 请求体 --------------
class SchemaSyntaxCalibratorRequest(BaseRequest):
    low_code_platform_schema: str = Field(..., description="需要矫正修改的Schema JSON字符串（兼容低代码引擎）")
    errors: List[str] = Field(..., description="已识别到的Schema JSON字符串语法问题")

# -------------- 响应数据体（专属data结构） --------------
class SchemaSyntaxCalibratorResponseData(BaseModel):
    low_code_platform_schema: str = Field(..., description="矫正后的Schema JSON字符串（兼容低代码引擎）")
    changes: List[str] = Field(..., description="修改记录列表")

# -------------- 响应体 --------------
class SchemaSyntaxCalibratorResponse(BaseResponse[SchemaSyntaxCalibratorResponseData]):
    code: int = Field(200)
    msg: str = Field("schema syntax calibrator success")



