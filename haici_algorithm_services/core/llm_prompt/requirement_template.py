"""需求文档模板配置 - 多场景Markdown模板，对齐秒搭平台格式"""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional

# ============ 结构化模型（对齐Markdown模板字段） ============
class SystemOverview(BaseModel):
    """系统概述"""
    name: str = Field(description="系统名称")
    description: str = Field(description="系统描述")
    version: str = Field(default="v1.0", description="版本号")

class FunctionModule(BaseModel):
    """功能模块"""
    module_name: str = Field(description="模块名称，如教师信息录入")
    sub_functions: List[str] = Field(default_factory=list, description="子功能列表，每个子功能为Markdown列表项")

class TargetUser(BaseModel):
    """目标用户"""
    user_role: str = Field(description="用户角色")
    user_description: str = Field(description="用户职责/使用场景")

class DesignStyle(BaseModel):
    """设计风格"""
    color_scheme: Dict[str, str] = Field(default_factory=dict, description="配色方案，如{'主色调': '#1E3A8A'}")
    visual_details: List[str] = Field(default_factory=list, description="视觉细节列表")
    layout: str = Field(description="整体布局描述")

class RequirementDocumentMarkdown(BaseModel):
    """Markdown格式需求文档结构化模型"""
    title: str = Field(description="文档标题，如XX系统需求文档")
    system_overview: SystemOverview = Field(description="系统概述")
    function_modules: List[FunctionModule] = Field(default_factory=list, description="功能模块列表")
    target_user: TargetUser = Field(description="目标用户")
    design_style: Optional[DesignStyle] = Field(default=None, description="设计风格（可选）")
    notes: Optional[str] = Field(default=None, description="备注信息")

# ============ 轻量格式化函数（兜底修正） ============
def format_markdown(content: str) -> str:
    """轻量Markdown格式化函数，修正常见格式问题"""
    if not content:
        return ""

    # 1. 统一缩进（替换4空格为2空格，对齐Markdown规范）
    content = content.replace("    - ", "  - ")

    # 2. 补全缺失的标题层级（如只有### 2.1 没有## 2）
    lines = content.split("\n")
    title_levels = set()
    new_lines = []
    current_second_level = ""

    for line in lines:
        stripped = line.strip()
        # 检测三级标题（### 2.X XXX）
        if stripped.startswith("### 2."):
            # 提取二级标题编号（如 2.1 → 2）
            second_level_num = stripped.split(".")[0].replace("### ", "")
            second_level_title = f"## {second_level_num} 系统功能" if second_level_num == "2" else f"## {second_level_num} 其他"

            # 如果当前二级标题未添加，先添加
            if current_second_level != second_level_title:
                current_second_level = second_level_title
                new_lines.append(second_level_title)
        new_lines.append(line)

    content = "\n".join(new_lines)

    # 3. 修正列表格式（确保列表项前无多余空行）
    content = content.replace("\n\n- ", "\n- ")

    # 4. 统一空行（标题后加空行，提升可读性）
    lines = content.split("\n")
    final_lines = []
    for i, line in enumerate(lines):
        final_lines.append(line)
        # 标题行后加空行（#/##/###开头）
        if line.strip().startswith(("# ", "## ", "### ")) and i < len(lines)-1 and lines[i+1].strip() != "":
            final_lines.append("")

    return "\n".join(final_lines).strip()


########################
class RequirementMarkdownTemplate:
    """多场景/多领域Markdown需求文档模板"""
    def __init__(self):
        # 通用兜底模板（增强版）
        self.GENERAL_TEMPLATE = """# {title}
**文档版本**：{version}
**所属领域**：{domain}

## 1. 文档概述
### 1.1 文档目的
{doc_purpose}
### 1.2 适用范围
{scope}

## 2. 核心需求
### 2.1 功能需求
{func_requirements}
### 2.2 非功能需求
{non_func_requirements}（性能/安全/兼容性等）

## 3. 交互逻辑
{interaction_logic}

## 4. 验收标准
{acceptance_standard}

## 5. 补充说明
{supplement}
"""

        # 垂直领域模板 - 医疗
        self.MEDICAL_TEMPLATE = """# {title}
        **所属系统**：医疗{system_type}系统
        **合规要求**：{compliance}（如HIPAA/国密等）

        ## 1. 业务场景
        {medical_scene}（门诊/住院/检验等）

        ## 2. 功能模块
        {medical_modules}（患者信息管理/医嘱开具/数据溯源等）

        ## 3. 数据规范
        ### 3.1 医疗数据字段
        {medical_fields}（需符合医疗数据元标准）
        ### 3.2 隐私保护
        {privacy_rules}（脱敏/访问权限/日志审计）

        ## 4. 集成对接
        {integration}（HIS/LIS/PACS等系统对接）

        ## 5. 验收要求
        {medical_acceptance}（需通过医疗软件合规检测）
        """

        # 垂直领域模板 - 商业
        self.COMMERCIAL_TEMPLATE = """# {title}
        **业务线**：{business_line}（电商/零售/金融等）
        **核心指标**：{core_metrics}（GMV/转化率/客单价等）

        ## 1. 业务背景
        {business_background}

        ## 2. 功能设计
        ### 2.1 核心流程
        {core_process}（下单/支付/退款/营销等）
        ### 2.2 权限管控
        {permission_control}（商户/运营/管理员等角色）

        ## 3. 数据埋点
        {data_tracking}（行为埋点/转化链路/异常监控）

        ## 4. 容灾要求
        {disaster_recovery}（峰值处理/数据备份/降级策略）
        """

        # 垂直领域模板 - 建筑设计
        self.ARCHITECTURE_TEMPLATE = """# {title}
        **项目类型**：{project_type}（住宅/商业/公共建筑等）
        **规范依据**：{specification}（国标/地方规范/消防要求等）

        ## 1. 设计范围
        {design_scope}（建筑/结构/机电等）

        ## 2. 功能需求
        {arch_functions}（空间布局/动线设计/荷载要求等）

        ## 3. 模型交付
        {model_delivery}（BIM模型版本/格式/精度要求）

        ## 4. 协同要求
        {collaboration}（设计方/施工方/甲方协同流程）
        """


    def get_template(self, template_type: str = "general", domain: str = "general") -> str:
        """获取指定类型+领域的模板"""
        # 基础模板映射
        base_template_map = {
            "general": self.GENERAL_TEMPLATE,
        }
        # 领域模板映射
        domain_template_map = {
            "medical": self.MEDICAL_TEMPLATE,
            "commercial": self.COMMERCIAL_TEMPLATE,
            "architecture": self.ARCHITECTURE_TEMPLATE
        }
        # 优先返回领域模板，无则返回基础模板（兜底用general）
        if domain in domain_template_map:
            return domain_template_map[domain]
        return base_template_map.get(template_type, self.GENERAL_TEMPLATE)

    # 新增：适配Markdown回写（前端修改后解析）
    def parse_markdown_to_doc(self, md_content: str) -> RequirementDocumentMarkdown:
        """将前端返回的Markdown解析为结构化模型（反向渲染）"""
        # 核心解析逻辑（示例：按标题层级提取字段）
        import re
        doc = RequirementDocumentMarkdown(title="")

        # 提取标题
        title_match = re.search(r"^# (.*)$", md_content, re.M)
        if title_match:
            doc.title = title_match.group(1)

        # 提取系统概述
        system_name_match = re.search(r"### 1.1 系统名称\n(.*)$", md_content, re.M)
        system_desc_match = re.search(r"### 1.2 系统描述\n(.*)$", md_content, re.M)
        if system_name_match and system_desc_match:
            doc.system_overview = SystemOverview(
                name=system_name_match.group(1),
                description=system_desc_match.group(1)
            )

        # 提取功能模块（简化版，可扩展）
        func_module_matches = re.findall(r"### 2.(\d+) (.*?)\n(.*?)(?=\n### 2.|$)", md_content, re.S)
        for idx, module_name, sub_funcs in func_module_matches:
            sub_functions = [f.strip() for f in sub_funcs.split("-") if f.strip()]
            doc.function_modules.append(FunctionModule(module_name=module_name, sub_functions=sub_functions))

        # 其他字段解析（目标用户/设计风格/备注）...
        return doc



# 全局模板实例
req_md_template = RequirementMarkdownTemplate()
