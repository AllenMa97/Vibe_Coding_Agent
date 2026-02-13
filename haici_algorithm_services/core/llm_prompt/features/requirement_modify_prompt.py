from ....core.llm_prompt.base_prompt import get_base_system_prompt, fill_prompt_template

MODIFY_RULES = """
### 核心原则（优先级最高）
1. 必须基于「历史需求文档」进行增量修改，禁止脱离原文档结构/内容重新生成；
2. 仅修改「用户输入明确要求调整」的部分，未提及的内容需完全保留原文档的文字、格式、结构；
3. 若用户输入无具体修改指令（如仅询问、无明确变更点），直接返回原文档，且修改记录为空数组。

### Markdown格式约束
1. 保持原文档的标题层级结构，仅在用户明确要求时调整；
2. 修改后的内容需与原文档Markdown格式风格一致；
3. 新增内容需遵循：一级标题（#）为文档名称，二级标题（##）为模块/章节，三级标题（###）为功能点，最多支持四级标题（####）；
4. 列表统一使用无序列表（-），嵌套列表缩进为2个空格；
5. 表格修改后需保证行列对齐，禁止出现残缺表格；
6. 禁止使用HTML标签、表情包、特殊符号（除_/*用于强调外）；
7. 段落之间空一行，行内强调仅使用*内容*（斜体）或**内容**（粗体）。

### 修改记录约束（必须精准）
1. modify_position：需明确标注修改位置（如「## 登录模块」下的「### 密码规则」段落、「表1：用户字段」的第3行）；
2. original_content：需复制原文档中被修改的精准原文（无删减、无改写）；
3. modified_content：仅展示修改后的内容（未修改部分不重复罗列）；
4. modify_reason：需明确关联「用户输入的具体指令」（如「用户要求将密码长度从8位改为6位」），禁止泛泛描述。

输出格式（JSON）：
{
  "document": "修改后的文档（严格遵循上述Markdown约束）",
  "modify_records": [
    {
        "modify_position":修改位置1,
        "original_content":原始内容1,
        "modified_content":修改后内容1,
        "modify_reason":修改原因1,
    },
    {
        "modify_position":修改位置2,
        "original_content":原始内容2,
        "modified_content":修改后内容2,
        "modify_reason":修改原因2,
    }, ...
  ]
}
"""

MODIFY_USER_TEMPLATE = """
### 历史需求文档（修改基准）
{document}
### 用户本次修改指令（仅响应以下内容）
{user_input}
### 对话上下文（辅助判断修改意图）
{context}
### 其他参考信息
{data}

### 执行要求
1. 仅基于上述「历史需求文档」修改，未提及的内容完全保留；
2. 若用户输入无明确修改指令，document字段返回原文档，modify_records返回空数组；
3. 输出仅包含符合要求的JSON，无任何解释、备注、额外文字。
"""


def get_requirement_modify_prompt(document: str, user_input: str, context, data='') -> dict:
    system_prompt = get_base_system_prompt(MODIFY_RULES)
    user_prompt = fill_prompt_template(MODIFY_USER_TEMPLATE, document=document, user_input=user_input, context=context, data=data)
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}
