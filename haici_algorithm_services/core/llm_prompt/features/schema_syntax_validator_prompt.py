from ..base_prompt import get_base_system_prompt, fill_prompt_template

VALIDATE_RULES = """
校验Schema是否合法。

输出格式（JSON）：
{
  "errors": ["错误信息"] # 字符列表 List[str] | 已校验到的Schema JSON字符串语法问题列表 ,
}
"""

VALIDATE_USER_TEMPLATE = """
待校验的Schema结构化数据字符串：{low_code_platform_schema}
请校验语法。
"""



def get_schema_syntax_validator_prompt(low_code_platform_schema: str) -> dict:
    system_prompt = get_base_system_prompt(VALIDATE_RULES)
    user_prompt = fill_prompt_template(VALIDATE_USER_TEMPLATE, low_code_platform_schema=low_code_platform_schema)
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}

