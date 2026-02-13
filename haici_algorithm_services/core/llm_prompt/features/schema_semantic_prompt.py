# Schema 文件语义理解器
from ..base_prompt import get_base_system_prompt, fill_prompt_template

SEMANTIC_RULES = """
用小白能理解的语言解释Schema内容。

输出格式（JSON）：
{
  "semantic_topic": "解释内容",   # 字符串 | Schema核心语义主题
  "business_domain": ["组件列表"],    # 字符串列表 List[str] | Schema所属业务域
}
"""

SEMANTIC_USER_TEMPLATE = """
user_input: {user_input}  # 字符串 | 用户本次输入
low_code_platform_schema：{low_code_platform_schema} # 字符串 | 需要用自然语言解析的Schema JSON字符串（兼容低代码引擎）
请解释。
"""


def get_schema_semantic_prompt(user_input, low_code_platform_schema: str) -> dict:
    system_prompt = get_base_system_prompt(SEMANTIC_RULES)
    user_prompt = fill_prompt_template(SEMANTIC_USER_TEMPLATE, user_input=user_input, low_code_platform_schema=low_code_platform_schema)
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}

