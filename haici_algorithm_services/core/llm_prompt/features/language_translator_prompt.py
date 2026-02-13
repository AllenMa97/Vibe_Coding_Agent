from ..base_prompt import get_base_system_prompt, fill_prompt_template

LANGUAGE_TRANSLATOR_RULES = "根据用户输入语种,对输入的内容进行翻译"

USER_TEMPLATE = """
用户输入：{user_input}
需要翻译的内容：{data}
请识别业务领域。
"""

def get_business_domain_prompt(user_input: str, data) -> dict:
    system_prompt = get_base_system_prompt(LANGUAGE_TRANSLATOR_RULES)
    user_prompt = fill_prompt_template(
        USER_TEMPLATE,
        user_input=user_input,
        data=data
    )
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}