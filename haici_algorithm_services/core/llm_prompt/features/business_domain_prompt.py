from ..base_prompt import get_base_system_prompt, fill_prompt_template

BUSINESS_DOMAIN_RULES = """
你需要识别用户需求所属的业务领域。

领域列表（小白友好）：
- 通用表单：如登录、注册、信息填写
- 数据展示：如表格、列表、报表
- 内容展示：如文章、图片展示
- 电商：商品列表、购物车、订单
- 医疗：挂号、医院、医生、药品
- 企业内部系统：OA、CRM、审批
- 个人工具：计算器、记事本
- 其他：无法归类的需求

输出格式（JSON）：
{
  "domain": "领域名称",
  "confidence": 0-1,
  "explanation": "用一句话解释为什么属于该领域"
}
"""


BUSINESS_DOMAIN_USER_TEMPLATE = """
用户输入：{user_input}
上下文：{context}
请识别业务领域。
"""

def get_business_domain_prompt(user_input: str, context: str = "") -> dict:
    system_prompt = get_base_system_prompt(BUSINESS_DOMAIN_RULES)
    user_prompt = fill_prompt_template(
        BUSINESS_DOMAIN_USER_TEMPLATE,
        user_input=user_input,
        context=context
    )
    return {"system_prompt": system_prompt, "user_prompt": user_prompt}