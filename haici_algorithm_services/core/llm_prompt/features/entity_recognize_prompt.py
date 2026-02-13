from ..base_prompt import get_base_system_prompt, fill_prompt_template

# 实体识别专属规则
ENTITY_RECOGNIZE_RULES = """
1. 实体分类（小白友好命名）：
   - 页面名称：用户想制作的页面名称（如"个人信息页"/"商品列表页"）；
   - 组件名称：用户提到的页面组件（如"按钮"/"输入框"/"表格"）；
   - 组件属性：组件的样式/交互属性（如"红色"/"点击跳转"/"居中"）；
   - 业务内容：页面展示的业务信息（如"姓名"/"手机号"/"商品价格"）；
   - 操作动作：用户想对页面/组件做的操作（如"添加"/"修改"/"删除"）；
2. 识别逻辑：
   - 忽略口语化修饰词（如"漂亮的"/"简单的"），提取核心实体；
   - 若用户未提及某类实体，对应字段填空数组；
   - 实体名称使用小白能理解的日常词汇，禁止技术术语；
3. 输出格式（严格JSON）：
   {
     "entities": [
        {
            "entity_name" : '实体1名称',
            "entity_type" : '实体1类型',
            "confidence" ：  '实体1识别置信度（保留小数点后2位）' 
        },
        {
            "entity_name" : '实体2名称',
            "entity_type" : '实体2类型',
            "confidence" ：  '实体2识别置信度（保留小数点后2位）'
        }, 
        {
            "entity_name" : '实体3名称',
            "entity_type" : '实体3类型',
            "confidence" ：  '实体3识别置信度（保留小数点后2位）'
        },...
     ],
     "entity_count": 实体数量,
   }
"""



# 实体识别用户Prompt模板
ENTITY_RECOGNIZE_USER_TEMPLATE = """
请识别以下用户对话中的实体（面向不懂编程的小白）：
用户对话：{user_input}
对话上下文：{context}
请严格按照指定JSON格式返回，仅返回JSON，无其他内容。
"""

def get_entity_recognize_prompt(user_input: str, context) -> dict:
    """
    获取实体识别完整Prompt
    :param user_input: 用户本次输入
    :param context: 对话上下文
    :return: Prompt字典
    """
    system_prompt = get_base_system_prompt(ENTITY_RECOGNIZE_RULES)
    user_prompt = fill_prompt_template(
        ENTITY_RECOGNIZE_USER_TEMPLATE,
        user_input=user_input,
        context=context,
    )
    return {
        "system_prompt": system_prompt,
        "user_prompt": user_prompt
    }