from ..base_prompt import get_base_system_prompt, fill_prompt_template

# 意图澄清专属规则
INTENT_CLARIFY_RULES = """
1. 澄清逻辑（面向小白）：
   - 仅当意图识别结果模糊/冲突时，生成引导式澄清问题；
   - 问题需口语化、简短（不超过20字），避免技术术语；
   - 优先用选择题（如"你想添加按钮还是输入框？"），而非开放式问题；
   - 若意图清晰，无需澄清，返回空字符串；
2. 输出格式（严格JSON）：
   {
     "first_level_intent": 澄清后的第一层意图,
     "second_level_intent": 澄清后的第二层意图,
     "need_clarify": 布尔型 true/false（是否需要澄清）,
     "clarify_question": "澄清问题（小白语言）",
     "clarify_suggestions": ["选项1", "选项2"...]（可选，选择题选项）
   }
"""


# 意图澄清用户Prompt模板
INTENT_CLARIFY_USER_TEMPLATE = """
请判断是否需要澄清用户意图，并生成小白友好的澄清问题：
用户本次输入：{user_input}
已识别的一级意图：{recognized_first_level_intent}
已识别的二级意图：{recognized_second_level_intent}
已识别实体：{recognized_entities}
对话上下文：{context}
请严格按照指定JSON格式返回，仅返回JSON，无其他内容。
"""


def get_intent_clarify_prompt(
    user_input: str,
    recognized_first_level_intent: str,
    recognized_second_level_intent: str,
    recognized_entities: str,
    context: str = ""
) -> dict:
    """
    获取意图澄清完整Prompt
    :param user_input: 用户本次输入
    :param recognized_first_level_intent: 已识别的一级意图
    :param recognized_second_level_intent: 已识别的二级意图
    :param recognized_entities: 已识别的实体
    :param context: 对话上下文
    :return: Prompt字典
    """
    system_prompt = get_base_system_prompt(INTENT_CLARIFY_RULES)
    user_prompt = fill_prompt_template(
        INTENT_CLARIFY_USER_TEMPLATE,
        user_input=user_input,
        recognized_first_level_intent=recognized_first_level_intent,
        recognized_second_level_intent=recognized_second_level_intent,
        recognized_entities=recognized_entities,
        context=context
    )
    return {
        "system_prompt": system_prompt,
        "user_prompt": user_prompt
    }