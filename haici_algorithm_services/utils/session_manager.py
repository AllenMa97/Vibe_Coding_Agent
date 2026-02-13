import pickle
import os
import aiohttp
import asyncio
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, Optional, Any
from dotenv import load_dotenv
from pathlib import Path
from .logger import get_logger

logger = get_logger(__name__)


# 加载自定义路径的.env文件
# 拼接路径：项目根目录/config/SESSION.env
env_path = Path(__file__).resolve().parent.parent / "config" / "SESSION.env"
# 验证.env文件是否存在
if not env_path.exists():
    raise FileNotFoundError(f"未找到配置文件：{env_path}")
# 加载.env文件
load_dotenv(dotenv_path=env_path, encoding="utf-8")

logger = get_logger(__name__)


# SESSION本地存储路径
SESSION_STORAGE_PATH = os.getenv("SESSION_STORAGE_PATH")

# 线程池大小，控制异步IO并发
EXECUTOR = ThreadPoolExecutor(max_workers=int(os.getenv("THREAD_POOL_MAX_WORKERS", 3)))

# 对话最大Loop数
MAX_LOOP = int(os.getenv("MAX_LOOP", 1))

# 后端数据库API
BACKEND_DB_API=os.getenv("BACKEND_DB_API")


# 会话状态枚举
class SessionStage:
    INIT = "INIT"  # 初始状态
    RECOGNITION = "RECOGNITION"  # 识别消歧阶段
    REQUIREMENT_SUGGESTIONS = "REQUIREMENT_SUGGESTIONS"  # 需求提议阶段
    REQUIREMENT_DOC = "REQUIREMENT_DOC"  # 需求文档阶段
    SCHEMA_GENERATION = "SCHEMA_GENERATION"  # Schema生成阶段
    MODIFICATION = "MODIFICATION"  # 修改阶段


# 会话数据模型
class SessionData:
    def __init__(self, session_id: str, user_id: Optional[str] = None):
        self.session_id = session_id
        self.user_id = user_id
        self.language_settings: str = "zh_CN"  # 用户设置的语言
        self.now_stage: SessionStage = SessionStage.INIT
        self.next_stage: SessionStage = SessionStage.INIT
        self.context: str = ""  # 对话上下文
        self.domain: str = "general" # 识别出的业务领域
        self.dialog_summary: str = "" # 生成的摘要内容
        self.entities = None  # 识别的实体列表 [{"entity_name":XXX, "entity_type":XXX, "confidence":XXX}, ... ]
        self.first_level_intent: str = ""  # 识别的第一层意图
        self.second_level_intent: str = ""  # 识别的第二层意图
        self.requirement_template: str = ""  # 最新需求文档模板
        self.requirement_doc: str = ""  # 最新需求文档
        self.requirement_doc_modify_history: list = []  # 需求文档修改记录
        self.low_code_platform_schema: str = ""  # 最新Schema JSON字符串
        self.low_code_platform_schema_modify_history: list = []  # Schema JSON字符串修改记录
        self.create_time = datetime.now()
        self.update_time = datetime.now()
        self.need_loop = False # 是否需要loop
        self.now_loop = 1 # 当前进入loop的次数
        self.max_loop = MAX_LOOP # 最大loop数
        self.session_data = None # 上一个函数所存储的data信息

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典，方便后续扩展数据库存储"""
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "language_settings": self.language_settings,
            "now_stage": self.now_stage,
            "next_stage": self.next_stage,
            "context": self.context,
            "domain": self.domain,
            "dialog_summary": self.dialog_summary,
            "entities": self.entities,
            "first_level_intent": self.first_level_intent,
            "second_level_intent": self.second_level_intent,
            "requirement_template": self.requirement_template,
            "requirement_doc": self.requirement_doc,
            "requirement_doc_modify_history": self.requirement_doc_modify_history,
            "low_code_platform_schema": self.low_code_platform_schema,
            "low_code_platform_schema_modify_history": self.low_code_platform_schema_modify_history,
            "create_time": self.create_time.timestamp(),
            "update_time": self.update_time.timestamp(),
            "need_loop": self.need_loop,
            "now_loop": self.now_loop,
            "max_loop": self.max_loop,
            'session_data': self.session_data,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SessionData":
        """从字典恢复对象，方便后续扩展数据库存储"""
        session = cls(session_id=data["session_id"], user_id=data["user_id"])
        session.language_settings = data["language_settings"]
        session.now_stage = data["now_stage"]
        session.next_stage = data["next_stage"]
        session.context = data["context"]
        session.domain = data["domain"]
        session.dialog_summary = data["dialog_summary"]
        session.entities = data["entities"]
        session.first_level_intent = data["first_level_intent"]
        session.second_level_intent = data["second_level_intent"]
        session.requirement_template = data["requirement_template"]
        session.requirement_doc = data["requirement_doc"]
        session.requirement_doc_modify_history = data["requirement_doc_modify_history"]
        session.low_code_platform_schema = data["low_code_platform_schema"]
        session.low_code_platform_schema_modify_history = data["low_code_platform_schema_modify_history"]
        session.create_time = datetime.fromtimestamp(data["create_time"])
        session.update_time = datetime.fromtimestamp(data["update_time"])
        session.need_loop = data["need_loop"]
        session.now_loop = data["now_loop"]
        session.max_loop = data["max_loop"]
        session.session_data = data["session_data"]
        return session

# 会话管理器（单例）
class SessionManager:
    def __init__(self):
        self.sessions: Dict[str, SessionData] = {}
        # 初始化存储目录
        if not os.path.exists(SESSION_STORAGE_PATH):
            os.makedirs(SESSION_STORAGE_PATH, exist_ok=True)
        # 预留数据库接口扩展入口
        self.use_database = False  # 默认为False，使用文件存储
        self.db_client = None  # 数据库客户端占位

    # -------------------------- 数据库接口（黑盒）- 需对接后端提供的接口 --------------------------
    async def _db_get_session(self, session_id: str) -> Optional[SessionData]:
        """
        调用后端数据库接口获取会话（黑盒）
        后续替换为实际的后端接口调用逻辑
        """
        try:
            async with aiohttp.ClientSession() as session:
                resp = await session.get(BACKEND_DB_API + str(session_id))
                if resp.status == 200:
                    tmp_data = await resp.json()
                    # TODO： 这里要补充从后端拿到数据后拼装的逻辑
                    data = tmp_data
                    return SessionData.from_dict(data)
            return None
        except Exception as e:
            logger.error(f"数据库接口查询失败：{e}")
            return None

        # try:
        #     # TODO: 替换为后端提供的数据库查询接口
        #     # 示例：response = await backend_db_client.get_session(session_id)
        #     # if response.success: return SessionData.from_dict(response.data)
        #     logger.debug(f"调用数据库接口查询会话：{session_id}（暂未实现）")
        #     return None  # 未实现时返回None，走后续逻辑
        # except Exception as e:
        #     logger.error(f"数据库接口查询会话{session_id}失败：{str(e)}")
        #     return None

    async def _db_update_session(self, session: SessionData) -> bool:
        """
        调用后端数据库接口更新会话（黑盒，异步）
        后续替换为实际的后端接口调用逻辑
        """
        try:
            # TODO: 替换为后端提供的数据库更新接口
            # 示例：response = await backend_db_client.update_session(session.to_dict())
            # return response.success
            logger.debug(f"调用数据库接口更新会话：{session.session_id}（暂未实现）")
            return True  # 未实现时返回True，不影响后续逻辑
        except Exception as e:
            logger.error(f"数据库接口更新会话{session.session_id}失败：{str(e)}")
            return False

    async def _db_clear_session(self, session_id: str) -> bool:
        """
        调用后端数据库接口删除会话（黑盒，异步）
        后续替换为实际的后端接口调用逻辑
        """
        try:
            # TODO: 替换为后端提供的数据库删除接口
            # 示例：response = await backend_db_client.delete_session(session_id)
            # return response.success
            logger.debug(f"调用数据库接口删除会话：{session_id}（暂未实现）")
            return True  # 未实现时返回True，不影响后续逻辑
        except Exception as e:
            logger.error(f"数据库接口删除会话{session_id}失败：{str(e)}")
            return False

    # -------------------------- 文件存储相关方法 --------------------------
    def _get_session_file_path(self, session_id: str) -> str:
        """获取会话文件的存储路径"""
        return os.path.join(SESSION_STORAGE_PATH, f"session_{session_id}.pkl")

    def _load_session_from_file(self, session_id: str) -> Optional[SessionData]:
        """从文件加载会话（同步）"""
        try:
            file_path = self._get_session_file_path(session_id)
            if os.path.exists(file_path):
                with open(file_path, "rb") as f:
                    session_data = pickle.load(f)
                logger.info(f"从文件加载会话：{session_id}")
                return session_data
        except Exception as e:
            logger.error(f"加载会话{session_id}失败：{str(e)}")
        return None

    def _save_session_to_file(self, session: SessionData) -> None:
        """保存会话到文件（同步）"""
        try:
            file_path = self._get_session_file_path(session.session_id)
            with open(file_path, "wb") as f:
                pickle.dump(session, f)
            logger.debug(f"会话{session.session_id}已保存到文件")
        except Exception as e:
            logger.error(f"保存会话{session.session_id}失败：{str(e)}")

    async def _async_save_session_to_file(self, session: SessionData) -> None:
        """异步保存会话到文件"""
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(EXECUTOR, self._save_session_to_file, session)

    async def _async_delete_session_file(self, session_id: str):
        """异步删除会话文件"""
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(EXECUTOR, self._delete_session_file, session_id)

    def _delete_session_file(self, session_id: str):
        """同步删除会话文件"""
        try:
            file_path = self._get_session_file_path(session_id)
            if os.path.exists(file_path):
                os.remove(file_path)
            logger.debug(f"会话{session_id}文件已删除")
        except Exception as e:
            logger.error(f"删除会话{session_id}文件失败：{str(e)}")

    # -------------------------- 核心业务方法（优先级：数据库→内存→文件） --------------------------
    async def get_session(self, session_id: str, user_id: Optional[str] = None) -> SessionData:
        """
        获取/初始化会话（优先级：数据库接口 → 内存 → 文件 → 新建）
        """
        # 1. 优先从数据库接口获取 (暂时关闭）
        # db_session = await self._db_get_session(session_id)
        # if db_session:
        #     # 数据库获取到则更新内存
        #     self.sessions[session_id] = db_session
        #     logger.info(f"从数据库加载会话：{session_id}")
        #     return db_session

        # 2. 数据库无则查内存
        if session_id in self.sessions:
            return self.sessions[session_id]

        # 3. 内存无则查文件
        file_session = self._load_session_from_file(session_id)
        if file_session:
            self.sessions[session_id] = file_session
            return file_session

        # 4. 都没有则新建
        new_session = SessionData(session_id, user_id)
        self.sessions[session_id] = new_session
        logger.info(f"初始化新会话：{session_id}")

        # 新建会话立即异步保存到文件（保底），数据库接口可后续批量同步
        await self._async_save_session_to_file(new_session)
        return new_session

    async def update_session(self, session_id: str, **kwargs):
        """
        更新会话（优先级：异步调用数据库接口 → 更新内存 → 异步保存文件）
        """
        if session_id not in self.sessions:
            raise ValueError(f"会话{session_id}不存在")

        # 1. 更新内存中的会话数据
        session = self.sessions[session_id]
        for k, v in kwargs.items():
            if hasattr(session, k):
                setattr(session, k, v)
            else:
                if v is not None and v != "":
                    setattr(session, k, v)
        session.update_time = datetime.now()

        # 2. 异步调用数据库接口更新（不阻塞）
        asyncio.create_task(self._db_update_session(session))

        # 3. 异步保存到文件（保底）
        await self._async_save_session_to_file(session)


    async def clear_session(self, session_id: str):
        """
        清除会话（优先级：异步调用数据库接口 → 清除内存 → 异步删除文件）
        """
        # 1. 异步调用数据库接口删除（不阻塞）
        asyncio.create_task(self._db_clear_session(session_id))

        # 2. 清除内存中的会话
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"清除内存中会话：{session_id}")

        # 3. 异步删除文件（保底）
        await self._async_delete_session_file(session_id)


# 单例实例
session_manager = SessionManager()