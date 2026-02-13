from haici_algorithm_services.api.schemas.feature_schemas.requirement_template_schemas import (
    RequirementTemplateRequest, RequirementTemplateResponse
)
from haici_algorithm_services.core.llm_prompt.features.requirement_template_prompt import get_requirement_template_prompt
from haici_algorithm_services.utils.llm_client import llm_client_singleton, LLMRequest
from haici_algorithm_services.utils.logger import get_logger

logger = get_logger(__name__)

class RequirementTemplateService:
    async def generate(self, request: RequirementTemplateRequest) -> RequirementTemplateResponse:
        domain = request.business_domain or "通用"
        prompt = get_requirement_template_prompt(domain, request.user_input, request.context)
        llm_request = LLMRequest(
            system_prompt=prompt["system_prompt"],
            user_prompt=prompt["user_prompt"],
            temperature=0.5
        )
        try:
            # 得到的是一个字典，里面有一串有Markdown格式在内的字符串，大概率是不能被直接转换成json的，更不太可能直接转为RequirementTemplateResponseData，所以手动封装一下
            result = await llm_client_singleton.call_llm(llm_request)


            if 'document' in result:
                logger.info(f"需求文档强制生成结果：{result}")
                return RequirementTemplateResponse(data={'document': result['document']})
            elif 'raw_content' in result:
                logger.info(f"需求文档强制生成结果：{result}")
                return RequirementTemplateResponse(data={'document': result['raw_content']})
            else:
                # 传入空对话历史
                backup_prompt = get_requirement_template_prompt(domain, '', '')
                backup_llm_request = LLMRequest(
                    system_prompt=backup_prompt["system_prompt"],
                    user_prompt=backup_prompt["user_prompt"],
                    temperature=1
                )
                # 得到的是一个字典，里面有一串有Markdown格式在内的字符串，大概率是不能被直接转换成json的，更不太可能直接转为RequirementTemplateResponseData，所以手动封装一下
                backup_result = await llm_client_singleton.call_llm(backup_llm_request)
                logger.info(f"需求文档强制生成结果：{backup_result}")
                return RequirementTemplateResponse(data={'document':backup_result['raw_content']})

        except Exception as e:  # 大概率是网络炸了
            logger.info("LLM调用多次后仍然请求失败，请检查一下网络是否通畅")
            # 传入空对话历史
            backup_prompt = get_requirement_template_prompt(domain, '', '')
            backup_llm_request = LLMRequest(
                system_prompt=backup_prompt["system_prompt"],
                user_prompt=backup_prompt["user_prompt"],
                temperature=1
            )
            # 得到的是一个字典，里面有一串有Markdown格式在内的字符串，大概率是不能被直接转换成json的，更不太可能直接转为RequirementTemplateResponseData，所以手动封装一下
            backup_result = await llm_client_singleton.call_llm(backup_llm_request)
            logger.info(f"出现网络故障，需求文档强制生成结果：{backup_result}")
            return RequirementTemplateResponse(data={'document': backup_result['raw_content']})

