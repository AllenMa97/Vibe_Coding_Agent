"""
国际化(i18n)支持模块
支持多语言错误消息
"""
import json
from pathlib import Path
from typing import Dict, Optional
from contextvars import ContextVar

# 当前语言上下文
current_language: ContextVar[str] = ContextVar("current_language", default="zh_CN")

# 语言资源缓存
_translations: Dict[str, Dict[str, str]] = {}


class I18n:
    """国际化管理类"""

    def __init__(self, locales_dir: Optional[str] = None):
        """
        初始化国际化管理器

        Args:
            locales_dir: 语言资源文件目录
        """
        if locales_dir is None:
            # 默认使用 src/locales 目录
            self.locales_dir = Path(__file__).parent.parent / "locales"
        else:
            self.locales_dir = Path(locales_dir)

        self._load_translations()

    def _load_translations(self):
        """加载所有语言资源文件"""
        global _translations

        if not self.locales_dir.exists():
            self.locales_dir.mkdir(parents=True, exist_ok=True)
            return

        for locale_file in self.locales_dir.glob("*.json"):
            locale = locale_file.stem  # 文件名（不含扩展名）
            try:
                with open(locale_file, "r", encoding="utf-8") as f:
                    _translations[locale] = json.load(f)
            except Exception as e:
                print(f"Failed to load locale file {locale_file}: {e}")

    def get(self, key: str, lang: Optional[str] = None, **kwargs) -> str:
        """
        获取翻译文本

        Args:
            key: 翻译键
            lang: 语言代码（如不指定则使用当前语言）
            **kwargs: 格式化参数

        Returns:
            翻译后的文本
        """
        if lang is None:
            lang = current_language.get()

        # 获取翻译
        translation = _translations.get(lang, {}).get(key)

        # 如果找不到翻译，尝试使用默认语言
        if translation is None and lang != "zh_CN":
            translation = _translations.get("zh_CN", {}).get(key)

        # 如果还是找不到，返回键本身
        if translation is None:
            translation = key

        # 格式化参数
        try:
            return translation.format(**kwargs)
        except KeyError:
            return translation

    def set_language(self, lang: str):
        """
        设置当前语言

        Args:
            lang: 语言代码
        """
        current_language.set(lang)

    def get_language(self) -> str:
        """获取当前语言"""
        return current_language.get()

    @staticmethod
    def get_supported_languages() -> list:
        """获取支持的语言列表"""
        return list(_translations.keys())


# 单一全局实例
i18n_single_global_case = I18n()


def t(key: str, lang: Optional[str] = None, **kwargs) -> str:
    """
    快捷翻译函数

    Args:
        key: 翻译键
        lang: 语言代码
        **kwargs: 格式化参数

    Returns:
        翻译后的文本
    """
    return i18n.get(key, lang, **kwargs)


def get_language_from_header(accept_language: Optional[str] = None) -> str:
    """
    从HTTP Accept-Language头解析语言

    Args:
        accept_language: Accept-Language头的值

    Returns:
        语言代码
    """
    if not accept_language:
        return "zh_CN"

    # 解析 Accept-Language 头
    # 例如: "zh-CN,zh;q=0.9,en;q=0.8"
    languages = []
    for lang in accept_language.split(","):
        parts = lang.strip().split(";")
        language = parts[0].strip()
        quality = 1.0

        if len(parts) > 1:
            try:
                quality = float(parts[1].split("=")[1])
            except (ValueError, IndexError):
                pass

        languages.append((language, quality))

    # 按优先级排序
    languages.sort(key=lambda x: x[1], reverse=True)

    # 查找第一个支持的语言
    supported = i18n.get_supported_languages()
    for language, _ in languages:
        # 尝试精确匹配
        normalized = language.replace("-", "_")
        if normalized in supported:
            return normalized

        # 尝试语言代码匹配（例如 zh 匹配 zh_CN）
        lang_code = language.split("-")[0]
        for supported_lang in supported:
            if supported_lang.startswith(lang_code):
                return supported_lang

    # 默认返回中文
    return "zh_CN"
