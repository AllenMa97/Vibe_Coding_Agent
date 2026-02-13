from ..base_prompt import get_base_system_prompt, fill_prompt_template

# Schema生成专属规则（小白→Schema，隐藏技术细节）
SCHEMA_GENERATOR_RULES = """
你是低代码平台的 Schema 生成专家。

输出格式（严格JSON，无多余内容）：
{
  "low_code_platform_schema": "完整的Schema JSON 字符串", # 字符串
  "user_explain": "用小白语言解释页面效果", # 字符串
  "changes": ["本次变更说明"] # 字符串列表
}
"""

SCHEMA_GENERATOR_USER_TEMPLATE = """
### 需求文档（核心依据）
{requirement_document}

### 对话信息
最新用户输入：{user_input}
对话上下文：{context}
语言: {lang}
参考数据: {data}

请按以下规则生成/更新Schema：
1. 严格遵循需求文档的结构和业务逻辑
2. 若为修改指令，仅调整对应部分，不改动其他内容
3. 生成的Schema必须可直接用于低代码平台渲染
"""

def get_schema_generator_prompt(
    requirement_document: str,
    user_input: str,
    context: str = "",
    lang: str = "",
    data = None,
) -> dict:
    # 拼接全局+专属System Prompt
    system_prompt = get_base_system_prompt(SCHEMA_GENERATOR_RULES)
    # 填充用户Prompt（处理空值）
    user_prompt = fill_prompt_template(
        SCHEMA_GENERATOR_USER_TEMPLATE,
        requirement_document=requirement_document or "无",
        user_input=user_input,
        context=context or "无",
        lang=lang or "zh-CN",
        data=data or "无"
    )
    return {
        "system_prompt": system_prompt,
        "user_prompt": user_prompt
    }