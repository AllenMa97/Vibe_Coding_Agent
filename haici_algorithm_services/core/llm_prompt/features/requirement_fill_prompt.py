from ..base_prompt import get_base_system_prompt, fill_prompt_template

FILL_RULES = """
### 核心原则
1. 填充依据：优先从「对话上下文」中提取「前置需求建议」「用户选择的模板/需求点」等信息，再结合用户本次输入补充内容；
2. 冗余处理：模板中冗余的占位符/示例内容，需替换为贴合用户需求的实际内容，无匹配内容时填「待补充」（禁止删除字段/表格/章节）；
3. 格式约束：严格遵循Markdown规范，与模板格式风格一致。

### Markdown格式约束
1. 标题层级严格遵循：一级标题（#）为文档名称，二级标题（##）为模块/章节，三级标题（###）为功能点，最多支持四级标题（####）；
2. 列表统一使用无序列表（-），嵌套列表缩进为2个空格；
3. 表格必须包含表头，且列数与模板一致，单元格内容禁止换行；
4. 代码块需标注语言类型（如```python），仅允许出现需求相关的伪代码/示例；
5. 禁止使用HTML标签、表情包、特殊符号（除_/*用于强调外）；
6. 段落之间空一行，行内强调仅使用*内容*（斜体）或**内容**（粗体）。

输出格式（JSON）：
{
  "document": "填充后的文档（严格遵循上述Markdown约束和注意事项）字符串",
  "changes": ["变更说明1", "变更说明2", "变更说明3", ...]
}
"""

FILL_USER_TEMPLATE = """
需要被填充的需求文档模板：{document}
用户需求：{user_input} 
对话上下文:{context}（重点提取其中的「前置需求建议」「用户选择的核心需求点」，作为填充依据）
请填充模板，需覆盖上下文提及的所有核心需求点，无匹配内容的字段填「待补充」。
"""


def get_requirement_fill_prompt(document: str, user_input: str, context) -> dict:
    system_prompt = get_base_system_prompt(FILL_RULES)
    user_prompt = fill_prompt_template(FILL_USER_TEMPLATE, document=document, user_input=user_input, context=context)
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}



