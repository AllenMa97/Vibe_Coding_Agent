# from ..base import get_base_system_prompt, fill_prompt_template
#
# DIALOG_SUMMARY_RULES = """
# 1. 对话摘要规则（小白友好）：
#    - 汇总多轮对话的核心需求，忽略闲聊/澄清内容；
#    - 摘要长度≤100字，语言口语化，无技术术语；
#    - 保留用户最终确认的需求，删除中间修改过程；
# 2. 输出格式（严格JSON）：
#    {
#      "chat_summary": "对话核心摘要（≤100字）",
#      "final_demand": "用户最终确认的需求（≤50字）"
#    }
# """
#
# CHAT_SUMMARY_USER_TEMPLATE = """
# 请为以下多轮对话生成核心摘要（面向小白）：
# 对话记录：{chat_history}
# 会话ID：{session_id}
# 请严格按照指定JSON格式返回，仅返回JSON，无其他内容。
# """
#
# def get_chat_summary_prompt(chat_history: str, session_id: str) -> dict:
#     system_prompt = get_base_system_prompt(DIALOG_SUMMARY_RULES)
#     user_prompt = fill_prompt_template(
#         CHAT_SUMMARY_USER_TEMPLATE,
#         chat_history=chat_history,
#         session_id=session_id
#     )
#     return {
#         "system_prompt": system_prompt,
#         "user_prompt": user_prompt
#     }

def get_dialog_summary_prompt(dialog_content: list, summary_length: int, summary_type: str) -> str:
    """生成对话摘要的LLM提示词"""
    prompt = f"""
    你需要对以下对话内容进行摘要：
    对话内容：{dialog_content}
    要求：
    1. 摘要类型：{summary_type}（brief=简洁版，仅保留核心信息；detail=详细版，保留关键细节）
    2. 长度限制：不超过{summary_length}个字
    3. 逻辑清晰，无冗余信息
    4. 汇总多轮对话的核心需求，忽略闲聊/澄清内容
    5. 保留用户最终确认的需求，删除中间修改过程
    """
    return prompt.strip()

# DIALOG_SUMMARY_RULES = """
# 1. 对话摘要规则（小白友好）：
#    - 汇总多轮对话的核心需求，忽略闲聊/澄清内容；
#    - 摘要长度≤100字，语言口语化，无技术术语；
#    - 保留用户最终确认的需求，删除中间修改过程；
# 2. 输出格式（严格JSON）：
#    {
#      "chat_summary": "对话核心摘要（≤100字）",
#      "final_demand": "用户最终确认的需求（≤50字）"
#    }
# """
