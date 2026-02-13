from ..base_prompt import get_base_system_prompt, fill_prompt_template

CALIBRATE_RULES = """
根据校验错误修正Schema。

输出格式（JSON）：
{
  "low_code_platform_schema": "XXX", # 字符串 | "修正后的Schema JSON字符串",
  "changes": ["XXX", "XXX", "XXX"] # 字符串列表 List[str] | ["变更说明"]
}
"""

CALIBRATE_USER_TEMPLATE = """
需要矫正修改的Schema JSON字符串（兼容低代码引擎）：{low_code_platform_schema}
错误信息字符串列表 List[str]（已识别到的Schema JSON字符串语法问题）：{errors} 
请修正。
"""


def get_schema_syntax_calibrator_prompt(low_code_platform_schema: str, errors: str) -> dict:
    system_prompt = get_base_system_prompt(CALIBRATE_RULES)
    user_prompt = fill_prompt_template(CALIBRATE_USER_TEMPLATE, low_code_platform_schema=low_code_platform_schema, errors=errors)
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}