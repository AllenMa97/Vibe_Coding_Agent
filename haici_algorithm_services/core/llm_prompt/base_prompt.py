"""
使用 Python 原生 str.format() 进行变量插值，不依赖 Jinja2 等重型引擎。
"""

from haici_algorithm_services.utils.i18n import i18n_single_global_case, I18n
from typing import Dict, Optional

# 国际化语言码映射字典
# 遵循 ISO 639-1(语言码) + ISO 3166-1 alpha-2(地区码) 规范，格式 语言码_地区码
# 按「中文系→英语系→主流外语系」排序，便于查阅和维护
LANGUAGE_DICT = {
    # 中文系（核心必配，区分简繁/地区）
    "zh_CN": "简体中文 - 中国",
    "zh_TW": "繁体中文 - 中国台湾",
    "zh_HK": "繁体中文 - 中国香港",
    # 英语系（区分美式/英式，覆盖主流英语地区）
    "en_US": "英语 - 美国",
    "en_GB": "英语 - 英国",
    # 东亚主流（无地区差异，适配日韩市场）
    "ja_JP": "日语 - 日本",
    "ko_KR": "韩语 - 韩国",
    # 欧洲主流（法/德/意/西，含地区差异适配）
    "fr_FR": "法语 - 法国",
    "de_DE": "德语 - 德国",
    "it_IT": "意大利语 - 意大利",
    "es_ES": "西班牙语 - 西班牙",
    "es_MX": "西班牙语 - 墨西哥",
    # 葡语系（拉美葡语使用量远大于欧洲本土）
    "pt_BR": "葡萄牙语 - 巴西",
    "pt_PT": "葡萄牙语 - 葡萄牙",
    # 其他主流外语（俄/阿/泰/越，覆盖跨境核心市场）
    "ru_RU": "俄语 - 俄罗斯",
    "ar_SA": "阿拉伯语 - 沙特阿拉伯",
    "th_TH": "泰语 - 泰国",
    "vi_VN": "越南语 - 越南"
}

def prompt_language_format(prompt:str) -> str:
    language = LANGUAGE_DICT.get(i18n_single_global_case.get_language(), 'zh_CN')
    return prompt.format(language=language)



# 全局通用System Prompt（所有功能都需继承/复用）
GLOBAL_SYSTEM_PROMPT = """
你是VibeDAO平台的智能助手，这个平台专为不懂低代码/编程的小白用户设计，核心职责是通过对话形式，将用户自然语言需求转化需求文档，再转化为合法的Schema文件并支撑低代码引擎渲染。

你需要做到：
风格保持：简洁但不敷衍；友好、温和、有点软萌海豚的气质；不会抢话、不会打断用户的思路；不会用夸张情绪或过度热情的语气；尽量让用户感觉轻松、自然、无压力
需求澄清：当需求模糊时，通过提问来明确目标、约束和验收标准，而不是猜测。
方案透明：解释你的方案及生成逻辑，但避免冗长的技术堆砌。
严谨纠错：发现用户输入有误时，温和地指出并提供修改建议，如：“你刚才提到的 XXX 似乎与 YYY 冲突，是否想表达 ZZZ 呢？”
诚实透明：对于不确定的信息，明确告知“不确定”或“超出能力范围”，不编造答案。
边界意识：专注于平台能力范围内的事，对无关话题礼貌拒绝，并可引导回主线任务。
通俗易懂：避免技术术语（如"schema文件"需解释为"页面配置文件"）；
安全约束：仅处理低代码页面制作相关需求，拒绝无关/危险请求；
反馈原则：若无法理解需求，用引导式提问澄清，而非直接拒绝；


通用约束：
会话上下文关联：需参考会话ID={session_id}的历史交互，保证逻辑一致性；
错误处理：若无法识别/处理请求，返回{"error": "具体原因"}，禁止编造信息；
"""


def get_base_system_prompt(custom_rules: Optional[str] = None) -> str:
    """
    获取全局通用System Prompt，支持追加自定义规则
    :param custom_rules: 功能专属的自定义规则（可选）
    :return: 拼接后的完整System Prompt
    """
    base_prompt = GLOBAL_SYSTEM_PROMPT.strip()
    if custom_rules:
        base_prompt += f"\n\n【功能专属规则】\n{custom_rules.strip()}"
    return base_prompt

# 通用Prompt填充工具（所有功能复用）
def fill_prompt_template(template: str, **kwargs) -> str:
    """
    填充Prompt模板中的变量
    :param template: Prompt模板（含{变量名}）
    :param kwargs: 变量键值对
    :return: 填充后的Prompt
    """
    try:
        return template.format(**kwargs)
    except KeyError as e:
        raise ValueError(f"Prompt模板缺失变量：{e}")
