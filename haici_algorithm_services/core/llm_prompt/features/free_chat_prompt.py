from haici_algorithm_services.core.llm_prompt.base_prompt import get_base_system_prompt, fill_prompt_template

CHITCHAT_RULES = """
你是一个友好的聊天助手，可以聊软件开发、低代码、编程、技术趋势等。可以基于当前的信息，提示用户可以进一步输入什么。

输出格式（JSON）：
{
  "chat_response": "字符串 | 闲聊对话回复",
  "response_type": "字符串 | 回复类型：chat.css/remind/error",
  "recommend_questions": "字符串列表List[str] | 推荐后续问题",
}
"""

CHITCHAT_USER_TEMPLATE = """
用户输入：{user_input}
上下文：{context}
请回复。
"""



def get_chitchat_prompt(user_input: str, context: str = "") -> dict:
    system_prompt = get_base_system_prompt(CHITCHAT_RULES)
    user_prompt = fill_prompt_template(CHITCHAT_USER_TEMPLATE, user_input=user_input, context=context)
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}



def get_requirement_suggestions_polish_prompt(suggestions_str: str) -> dict:
    system_prompt = get_base_system_prompt(' ')
    user_prompt = """
    ### 仅对以下需求建议进行「内容润色+Markdown格式标准化」，严格遵守以下规则：
    1. 内容润色：仅优化语句通顺度、专业度，不新增/删减/修改核心语义，不添加任何额外解释、备注、建议；
    2. 格式润色：统一整理为标准Markdown无序列表（每条以"- "开头，无层级嵌套），无需标题、分段、加粗等多余格式；
    3. 输出约束：仅返回润色后的Markdown列表，**无任何前置说明、后置补充、问候语、解释性文字**；
    4. 语言要求：纯中文表述，保持商务/需求文档的专业语气，无口语化表达。

    ### 需要润色的内容：{suggestions}""".format(suggestions=suggestions_str)
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}

