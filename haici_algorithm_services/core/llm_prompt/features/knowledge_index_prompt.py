from ....core.llm_prompt.base_prompt import get_base_system_prompt, fill_prompt_template

INDEX_RULES = """
根据内容生成用于检索的索引信息。

输出格式（JSON）：
{
  "keywords": ["关键词1", "关键词2", "关键词3", ...],
  "summary": "内容摘要",
  "embedding_text": "用于生成向量的文本"
}
"""

INDEX_USER_TEMPLATE = """
用户本次输入：{user_input}
对话上下文：{content}
请生成检索索引。
"""

def get_knowledge_index_prompt(user_input, content: str) -> dict:
    system_prompt = get_base_system_prompt(INDEX_RULES)
    user_prompt = fill_prompt_template(INDEX_USER_TEMPLATE, user_input=user_input, content=content)
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}

