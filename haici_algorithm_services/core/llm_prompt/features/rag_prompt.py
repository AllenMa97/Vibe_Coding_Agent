from ..base_prompt import get_base_system_prompt, fill_prompt_template

RAG_RULES = """
根据RAG结果回答用户问题。

输出格式（JSON）：
{
  "rag_answer": "RAG生成的答案",
  "reference_knowledge": ["答案参考的知识ID/标题1", "答案参考的知识ID/标题2", "答案参考的知识ID/标题3", ...]
}
"""

RAG_USER_TEMPLATE = """
用户本次输入：{user_input}
对话上下文：{context}
请回答问题。
"""


def get_rag_prompt(user_input: str, context: str) -> dict:
    system_prompt = get_base_system_prompt(RAG_RULES)
    user_prompt = fill_prompt_template(RAG_USER_TEMPLATE, user_input=user_input, context=context)
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}