from haici_algorithm_services.core.llm_prompt.base_prompt import get_base_system_prompt
from ..requirement_template import RequirementMarkdownTemplate

TEMPLATE_RULES = """
### 核心原则
1. 模板匹配优先级：context中提及的「用户选择的模板类型/前置需求建议」> 所属业务域 > 通用兜底；
2. 若context中包含「需求建议（suggestions）」，优先选择覆盖建议核心维度（如模块、参数、场景）的模板；
3. 无匹配模板时，使用通用兜底模板，禁止凭空生成模板内容。

### 输出要求
仅返回选中的完整Markdown模板内容，无额外解释、备注。
"""

PROMPT_TEMPLATE = """
你需要根据参考信息，选择适配的需求文档模板生成/修改Markdown内容：
1. 参考信息：
   - 所属业务域：{business_domain}
   - 用户本次输入：{user_input}
   - 对话上下文：{context}（重点关注其中的「需求建议」「用户选择的模板类型」等相关内容）
   
2. 模板列表（优先按领域匹配，无匹配则用通用兜底）：
   - 通用兜底模板：{general_template}
   - 医疗领域模板：{medical_template}
   - 商业领域模板：{commercial_template}
   - 建筑设计领域模板：{architecture_template}
"""

def get_requirement_template_prompt(business_domain, user_input, context):
    """构建包含所有模板的Prompt"""
    template_instance = RequirementMarkdownTemplate()
    user_prompt = PROMPT_TEMPLATE.format(
        business_domain=business_domain or "通用",
        user_input=user_input or "",
        context=context or "",
        general_template=template_instance.get_template("general"),
        medical_template=template_instance.get_template(domain="medical"),
        commercial_template=template_instance.get_template(domain="commercial"),
        architecture_template=template_instance.get_template(domain="architecture"),
    )
    system_prompt = get_base_system_prompt(TEMPLATE_RULES)
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}
