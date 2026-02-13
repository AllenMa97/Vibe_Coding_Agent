import os
import httpx
import asyncio
import aiohttp
import json
from typing import Dict, Optional, Any, AsyncGenerator
from pydantic import BaseModel
from dotenv import load_dotenv
from pathlib import Path

from .logger import get_logger
from .pattern import clean_think_tags


# 加载自定义路径的.env文件
# 拼接路径：项目根目录/config/LLM_API.env
env_path = Path(__file__).resolve().parent.parent / "config" / "LLM_API.env"
# 验证.env文件是否存在
if not env_path.exists():
    raise FileNotFoundError(f"未找到LLM配置文件：{env_path}")
# 加载.env文件
load_dotenv(dotenv_path=env_path, encoding="utf-8")

logger = get_logger(__name__)

# 从环境变量加载配置
def load_llm_config():
    """从自定义路径的.env文件加载LLM配置（支持多模型）"""
    # 获取选择的服务商（默认aliyun）
    provider = os.getenv("LLM_PROVIDER", "aliyun").lower()
    config = {
        "timeout": int(os.getenv("LLM_TIMEOUT", 30)),
        "max_retries": int(os.getenv("LLM_MAX_RETRIES", 20))
    }

    # 根据服务商加载对应配置
    if provider == "haici":
        config.update({
            "api_base": os.getenv("HAICI_API_BASE"),
            "api_key": os.getenv("HAICI_API_KEY"),
            "model": os.getenv("HAICI_MODEL"),  # 默认模型
            # 多模型映射（格式：模型名 -> 模型标识）
            "models": json.loads(os.getenv("HAICI_MODELS", "{}"))
        })
    elif provider == "aliyun":
        config.update({
            "api_base": os.getenv("ALIYUN_API_BASE"),
            "api_key": os.getenv("ALIYUN_API_KEY"),
            "model": os.getenv("ALIYUN_MODEL"),  # 默认模型
            # 多模型映射（格式：模型名 -> 模型标识）
            "models": json.loads(os.getenv("ALIYUN_MODELS", "{}"))
        })
    elif provider == "glm":
        config.update({
            "api_base": os.getenv("GLM_API_BASE"),
            "api_key": os.getenv("GLM_API_KEY"),
            "model": os.getenv("GLM_MODEL"),  # 默认模型
            # 多模型映射（格式：模型名 -> 模型标识）
            "models": json.loads(os.getenv("GLM_MODELS", "{}"))
        })
    else:
        raise ValueError(f"不支持的LLM服务商：{provider}，可选值：haici/aliyun/glm")

    logger.info(f"默认模型: {config['model']}")
    logger.info(f"多模型映射: {config['models']}")

    # 校验必要配置是否缺失
    required_keys = ["api_base", "api_key", "model", "timeout", "max_retries"]
    missing_keys = [k for k in required_keys if not config.get(k)]
    if missing_keys:
        raise EnvironmentError(f"LLM配置文件缺少必要字段：{', '.join(missing_keys)}")

    return config

# 加载配置（替换原硬编码的配置字典）
LLM_CONFIG = load_llm_config()



class LLMRequest(BaseModel):
    """LLM调用请求模型（增强多模型支持）"""
    system_prompt: str
    user_prompt: str
    temperature: float = 0.3  # LLM 超参
    max_tokens: int = 32768 # 32768是flash模型的最大数目
    response_format: Optional[Dict[str, Any]] = None  # JSON格式约束
    stream: bool = False  # 是否启用流式响应
    response_language: str = "zh_CN"  # 限制返回的语种，默认中文
    model: Optional[str] = None  # 新增：指定调用的模型名（优先级最高）

class LLMClient:
    """通用LLM访问器（所有Service复用）"""
    def __init__(self):
        self.client = httpx.AsyncClient(
            headers={"Authorization": f"Bearer {LLM_CONFIG['api_key']}"},
            timeout=LLM_CONFIG["timeout"]
        )
        # 从配置中读取多模型映射（关键：把配置文件的ALIYUN_MODELS读到客户端）
        self.model_mapping = LLM_CONFIG.get("models", {})  # 读取.env中的ALIYUN_MODELS
        self.default_model = LLM_CONFIG["model"]  # 读取默认模型

    # 新增：获取有效模型名（核心兼容逻辑）
    def _get_effective_model(self, request_model: Optional[str] = None) -> str:
        """
        获取最终要调用的模型名，优先级：
        1. 请求中指定的model参数（原始名/映射名）
        2. 配置中的默认model
        """
        # 1. 无请求模型 → 用默认模型
        if not request_model:
            logger.info(f"未指定模型，使用默认模型：{self.default_model}")
            return self.default_model

        # 2. 有请求模型 → 先查多模型映射
        mapped_model = self.model_mapping.get(request_model, request_model)

        # 3. 校验模型合法性（避免传错模型名）
        # 合法模型列表：默认模型 + 映射中的所有实际模型名
        valid_models = set(self.model_mapping.values()) | {self.default_model}
        if mapped_model not in valid_models:
            raise ValueError(
                f"指定的模型 {request_model}（映射后：{mapped_model}）不合法！\n"
                f"当前支持的有效模型：{list(valid_models)}"
            )

        logger.info(f"指定模型 {request_model} → 映射为 {mapped_model}（合法）")
        return mapped_model


    # 封装：通用获取stream参数的方法（核心）
    def _get_stream_flag(self, request: Any) -> bool:
        """
        灵活获取stream相关参数值，支持多参数名兼容
        :param request: 任意包含stream/stream_flag等参数的对象
        :return: 最终的stream布尔值
        优先级：stream_flag > stream（可自定义调整）
        """
        # 定义允许的stream相关参数名（按优先级排序）
        stream_param_names = ["stream_flag", "stream"]

        for param_name in stream_param_names:
            # 安全获取属性：存在则返回值，不存在则跳过
            if hasattr(request, param_name):
                value = getattr(request, param_name)
                # 处理None值（比如stream_flag未传时，取下一个参数）
                if value is not None:
                    return bool(value)

        # 所有参数都不存在/为None时，默认返回False
        return False

    async def free_call_llm(self, prompt_str, temperature=0, model: Optional[str] = None) -> str:
        retry_count = 0
        while retry_count < LLM_CONFIG["max_retries"]:
            try:
                # 获取有效模型名
                effective_model = self._get_effective_model(model)

                payload = {
                    "model": effective_model,
                    "messages": prompt_str,
                    "temperature": temperature,
                    "stream": False  # 强制非流式
                }
                # 发送POST请求
                response = await self.client.post(
                    LLM_CONFIG["api_base"].rstrip("/"),
                    timeout=LLM_CONFIG["timeout"],
                    json=payload
                )
                response.raise_for_status()
                llm_resp = response.json()

                content = llm_resp["choices"][0]["message"]["content"].strip()
                cleaned_content = clean_think_tags(content)
                return cleaned_content

            except Exception as e:
                retry_count += 1
                logger.error(f"LLM调用失败（free_call_llm）（重试{retry_count}/{LLM_CONFIG['max_retries']}）：{str(e)}")
                if retry_count >= LLM_CONFIG["max_retries"]:
                    raise Exception(f"LLM调用多次后仍然请求失败：{str(e)}")

    async def call_llm(self, request: LLMRequest) -> Dict[str, Any]:
        """
        调用LLM并返回结构化结果（支持动态指定模型）
        :param request: LLM请求参数
        :return: LLM响应（已解析JSON）
        """

        """非流式调用"""
        if self._get_stream_flag(request):
            raise ValueError("非流式调用方法不支持stream=True，请使用call_llm_stream方法")

        retry_count = 0
        while retry_count < LLM_CONFIG["max_retries"]:
            try:
                # 获取有效模型名
                effective_model = self._get_effective_model(request.model)

                messages = [
                    {"role": "system", "content": request.system_prompt},
                    {"role": "user", "content": request.user_prompt}
                ]
                payload = {
                    "model": effective_model,  # 替换为动态模型
                    "messages": messages,
                    "temperature": request.temperature,
                    "max_tokens": request.max_tokens,
                    "response_language": request.response_language,  # 限制返回的语种
                    "stream": False  # 强制非流式
                }
                # 强制JSON格式输出（如需）
                if request.response_format:
                    payload["response_format"] = request.response_format

                # 发送请求
                response = await self.client.post(
                    LLM_CONFIG["api_base"].rstrip("/"),
                    timeout=LLM_CONFIG["timeout"],
                    json=payload
                )
                logger.info(f"【response】： {response}")
                response.raise_for_status()
                llm_resp = response.json()

                # 解析响应（提取content并尝试转JSON）
                tmp_content = llm_resp["choices"][0]["message"]["content"].strip()
                content = clean_think_tags(tmp_content)

                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    logger.warning(f"LLM返回非JSON格式：{content}")
                    return {"raw_content": content}

            except Exception as e:
                retry_count += 1
                logger.error(f"LLM调用失败（call_llm）（重试{retry_count}/{LLM_CONFIG['max_retries']}）：{str(e)}")
                if retry_count >= LLM_CONFIG["max_retries"]:
                    raise Exception(f"LLM调用多次后仍然请求失败：{str(e)}")

    async def call_llm_stream(self, request: LLMRequest) -> AsyncGenerator[str, None]:
        """
        流式调用LLM，逐块返回响应内容（支持动态指定模型）
        :param request: LLM请求参数（stream需为True）
        :return: 异步生成器，逐块返回文本内容
        """
        # 改用封装的方法获取stream值
        stream_flag = self._get_stream_flag(request)
        if not stream_flag:
            raise ValueError("流式调用方法要求stream/stream_flag=True")

        retry_count = 0
        while retry_count < LLM_CONFIG["max_retries"]:
            try:
                # 新增：获取有效模型名
                effective_model = self._get_effective_model(request.model)

                # 构造OpenAI兼容请求体
                messages = [
                    {"role": "system", "content": request.system_prompt},
                    {"role": "user", "content": request.user_prompt}
                ]
                payload = {
                    "model": effective_model,
                    "messages": messages,
                    "temperature": request.temperature,
                    "max_tokens": request.max_tokens,
                    "stream": True,  # 启用流式
                    "response_language": request.response_language,  # 限制返回的语种
                    "stream_options": {"include_usage": False}  # 可选：排除usage统计
                }
                # 流式模式下不强制JSON格式（避免解析异常）
                if request.response_format:
                    logger.warning("流式调用暂不支持response_format约束，已忽略该参数")

                # # 用aiohttp的流式请求（异步流式处理优化更好，适合大文件上传 / 下载、长连接）
                # async with aiohttp.ClientSession(headers=self.client.headers) as session:
                #     async with session.post(
                #             f"{self.client.base_url}",
                #             json=payload,
                #             timeout=aiohttp.ClientTimeout(total=LLM_CONFIG["timeout"])
                #     ) as response:
                #         logger.info(f"aiohttp response:{response}")
                #         response.raise_for_status()
                #
                #         # 逐行解析流式响应
                #         async for line in response.content:
                #             # 解码字节流为字符串，去除首尾空白
                #             line = line.decode('utf-8').strip()
                #             if not line:
                #                 continue
                #             # 处理OpenAI流式响应格式（data: xxx）
                #             if line.startswith("data: "):
                #                 line = line[6:]
                #                 if line == "[DONE]":  # 流式结束标记
                #                     break
                #                 try:
                #                     chunk = json.loads(line)
                #                     # 提取当前块的内容
                #                     tmp_content = chunk["choices"][0]["delta"].get("content", "")
                #                     content = clean_think_tags(tmp_content)
                #                     if content:
                #                         yield content
                #                 except json.JSONDecodeError as e:
                #                     logger.warning(f"解析流式响应块失败：{line}，错误：{e}")
                #                 except KeyError as e:
                #                     logger.warning(f"流式响应块缺少关键字段：{e}，块内容：{line}")
                # return  # 正常结束

                # 使用httpx的流式请求（比较容易上手）
                async with self.client.stream(
                        "POST",
                        LLM_CONFIG["api_base"].rstrip("/"),
                        json=payload,
                        timeout=LLM_CONFIG["timeout"]
                ) as response:
                        logger.info(f"httpx response: {response}")
                        response.raise_for_status()

                        # 逐行解析流式响应
                        async for line in response.aiter_lines():
                            line = line.strip()
                            if not line:
                                continue
                            # 处理OpenAI流式响应格式（data: xxx）
                            if line.startswith("data: "):
                                line = line[6:]
                                if line == "[DONE]":  # 流式结束标记
                                    break
                                try:
                                    chunk = json.loads(line)
                                    # 提取当前块的内容
                                    tmp_content = chunk["choices"][0]["delta"].get("content", "")
                                    content = clean_think_tags(tmp_content)
                                    if content:
                                        yield content
                                except json.JSONDecodeError as e:
                                    logger.warning(f"解析流式响应块失败：{line}，错误：{e}")
                                except KeyError as e:
                                    logger.warning(f"流式响应块缺少关键字段：{e}，块内容：{line}")

                return  # 正常结束

            except Exception as e:
                retry_count += 1
                logger.error(f"流式LLM调用失败（call_llm_stream）（重试{retry_count}/{LLM_CONFIG['max_retries']}）：{str(e)}")
                if retry_count >= LLM_CONFIG["max_retries"]:
                    raise Exception(f"流式LLM调用多次失败：{str(e)}")

    async def close(self):
        """关闭客户端连接"""
        await self.client.aclose()


# 单例模式（避免重复创建客户端）
llm_client_singleton = LLMClient()
