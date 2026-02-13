# 需求提议器
from haici_algorithm_services.core.llm_prompt.base_prompt import get_base_system_prompt, fill_prompt_template

# 需求建议生成规则（按功能/非功能/交互逻辑三大类，通用适配所有场景）
SUGGESTIONS_RULES = """
### 核心原则（优先级最高）
1. 生成依据：严格基于「用户输入+对话上下文+算法识别的业务域+一/二级意图」创作，贴合用户核心诉求，不凭空生成，不推荐用户未提及的复杂功能；
2. 分类要求：必须按**功能建议、非功能建议、交互逻辑建议**三大类生成，每类2-3条，总数6-9条，不遗漏类别，不超量；
3. 内容要求：每类建议均为需求文档撰写的前置铺垫，贴合对应维度的专业定义，同时语言口语化、无技术黑话，像贴心提醒，适配用户闲聊式的需求表达；
4. 绝对禁止：不写死任何具体业务场景，不使用生硬的开发术语，不新增用户诉求外的复杂度。

### 各分类定义（LLM严格遵循，避免分类混乱）
1. 功能建议：围绕产品**核心业务功能的设计/补充**，聚焦“做什么”，如功能模块的完善、核心能力的细化、功能边界的明确等；
2. 非功能建议：围绕产品**性能/体验/合规/兼容性**等非业务功能的要求，聚焦“做得怎么样”，如响应速度、兼容性、数据安全、易用性等；
3. 交互逻辑建议：围绕产品**用户操作流程/界面交互的设计**，聚焦“怎么操作”，如操作步骤的简化、页面跳转逻辑、交互反馈的明确等。

### 表述与格式规范
1. 表述风格：聊天式贴心提醒，如“建议明确XX”“建议补充XX”“建议界定XX”，短句为主，简洁可落地；
2. 输出格式：严格JSON，key仅为`suggestions`，值为数组，数组内每条建议需**明确标注所属类别**（如「功能建议」：xxx），无任何额外内容；
3. 其他要求：无特殊符号、表情包，每条建议指向需求文档的具体撰写点，不模糊。

### 输出格式
{
  "suggestions": [
    "「功能建议」：xxx",
    "「功能建议」：xxx",
    "「非功能建议」：xxx",
    "「非功能建议」：xxx",
    "「交互逻辑建议」：xxx",
    "「交互逻辑建议」：xxx"
  ]
}
"""

# 需求建议用户模板（通用版，保留所有算法参数，无具体场景）
PROMPT_SUGGESTIONS = """
请根据用户的需求表达，为其生成需求文档撰写的前置建议，**必须按功能建议、非功能建议、交互逻辑建议三大类生成**，每类2-3条，总数6-9条。
所有建议贴合用户核心诉求，语言口语化、无技术黑话，可直接落地到需求文档撰写。

参考信息：
- 所属业务域：{business_domain}
- 用户本次输入：{user_input}
- 对话上下文：{context}
- 第一层意图：{first_level_intent}
- 第二层意图：{second_level_intent}
- 其他参考信息: {data}

执行要求：
1. 仅基于上述参考信息生成，贴合用户核心诉求，不凭空创作；
2. 仅返回指定JSON格式的字符串，无任何解释、备注、问候语等额外内容；
3. 不写死任何具体业务场景，适配用户的任意需求表达。
"""




def get_requirement_suggestion_prompt(business_domain, user_input, context, first_level_intent, second_level_intent, data):
    """构建需求文档前置建议的Prompt（通用版，适配所有业务场景）
       :param business_domain: 算法识别的所属业务域（如电商、教育、企业服务等）
       :param user_input: 用户本次的输入内容（轻松闲聊式表达）
       :param context: 对话上下文，补充用户历史表达
       :param first_level_intent: 算法识别的第一层意图
       :param second_level_intent: 算法识别的第二层意图
       :return: 包含system_prompt和user_prompt的字典
       """
    user_prompt = PROMPT_SUGGESTIONS.format(
        business_domain=business_domain or "通用",
        user_input=user_input or "",
        context=context or "",
        first_level_intent=first_level_intent or "",
        second_level_intent=second_level_intent or "",
        data=data or "",
    )
    # 或者
    # user_prompt = fill_prompt_template(PROMPT_SUGGESTIONS, business_domain=business_domain, user_input=user_input, context=context)
    system_prompt = get_base_system_prompt(SUGGESTIONS_RULES)

    return {"system_prompt": system_prompt, "user_prompt": user_prompt}
