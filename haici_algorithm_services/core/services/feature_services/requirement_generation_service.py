#  强制生成需求文档的服务
from haici_algorithm_services.api.schemas.feature_schemas.requirement_generation_schemas import (
    RequirementGenerationRequest, RequirementGenerationResponse
)
from haici_algorithm_services.core.llm_prompt.features.business_domain_prompt import get_business_domain_prompt
from haici_algorithm_services.core.llm_prompt.features.requirement_template_prompt import get_requirement_template_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

class RequirementGenerationService:
    async def generation(self, request: RequirementGenerationRequest) -> RequirementGenerationResponse:
        domain_prompt = get_business_domain_prompt(user_input=request.user_input, context=request.context)
        llm_request = LLMRequest(
            system_prompt=domain_prompt["system_prompt"],
            user_prompt=domain_prompt["user_prompt"],
            temperature=0.5
        )
        llm_result = await llm_client_singleton.call_llm(llm_request)  # 得到的BusinessDomainResponseData
        # 确保返回所有必填字段，即使LLM返回不完整
        domain_result = llm_result.get("domain", "通用"),
        template_prompt = get_requirement_template_prompt(business_domain=domain_result, user_input=request.user_input, context=request.context)
        llm_request = LLMRequest(
            system_prompt=template_prompt["system_prompt"],
            user_prompt=template_prompt["user_prompt"],
            temperature=1
        )
        llm_result = await llm_client_singleton.call_llm(llm_request)  # 得到的RequirementGenerationResponseData

        if 'document' in llm_result:
            logger.info(f"需求文档强制生成结果：{llm_result}")
            return RequirementGenerationResponse(data={'document': llm_result['document']})
        elif 'raw_content' in llm_result:
            logger.info(f"需求文档强制生成结果：{llm_result}")
            return RequirementGenerationResponse(data={'document': llm_result['raw_content']})
        else:
            backup_user_input = '通用化的需求文档'
            backup_context = '用户需求不明确且模糊，需要直接生成一个通用的需求文档'
            backup_prompt = get_requirement_template_prompt("通用", backup_user_input, backup_context)
            backup_llm_request = LLMRequest(
                system_prompt=backup_prompt["system_prompt"],
                user_prompt=backup_prompt["user_prompt"],
                temperature=1
            )
            # 得到的是一个字典，里面有一串有Markdown格式在内的字符串，大概率是不能被直接转换成json的，更不太可能直接转为RequirementTemplateResponseData，所以手动封装一下
            backup_result = await llm_client_singleton.call_llm(backup_llm_request)
            logger.info(f"需求文档强制生成结果：{backup_result}")
            if 'document' in backup_result:
                return RequirementGenerationResponse(data={'document': llm_result['document']})
            elif 'raw_content' in backup_result:
                return RequirementGenerationResponse(data={'document': llm_result['raw_content']})
