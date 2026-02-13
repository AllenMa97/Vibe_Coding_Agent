from ..base_prompt import get_base_system_prompt, fill_prompt_template

MODIFY_RULES = """
根据用户自然语言指令修改Schema。

输出格式（JSON）：
{
  "low_code_platform_schema": "修改后的Schema JSON字符串",
  "changes": ["变更说明"]  # 修改记录（字符串列表 List[str] ）
}
"""

MODIFY_USER_TEMPLATE = """
当前Schema JSON字符串（兼容低代码引擎）：{low_code_platform_schema}
用户本次输入：{user_input}
对话上下文：{context}
请修改。
"""




def get_schema_modify_prompt(low_code_platform_schema: str, user_input: str, context) -> dict:
    system_prompt = get_base_system_prompt(MODIFY_RULES)
    user_prompt = fill_prompt_template(MODIFY_USER_TEMPLATE, low_code_platform_schema=low_code_platform_schema, user_input=user_input, context=context)
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}