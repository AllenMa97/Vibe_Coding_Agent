from ..base_prompt import get_base_system_prompt, fill_prompt_template

RECOMMEND_RULES = """
根据用户需求推荐示例Schema。

输出格式（JSON）：
{
  "recommendations": [
    {
      "name": "示例名称1",
      "description": "示例描述1",
      "low_code_platform_schema": "示例Schema JSON字符串1"
    },
    {
      "name": "示例名称2",
      "description": "示例描述2",
      "low_code_platform_schema": "示例Schema JSON字符串2"
    }, ...
  ]
}
"""

RECOMMEND_USER_TEMPLATE = """
用户本次输入：{user_input}
对话上下文：{context}
请推荐示例Schema。
"""



def get_schema_recommend_prompt(user_input: str, context) -> dict:
    system_prompt = get_base_system_prompt(RECOMMEND_RULES)
    user_prompt = fill_prompt_template(RECOMMEND_USER_TEMPLATE, user_input=user_input, context=context)
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}