# RAG

from fastapi import APIRouter
from haici_algorithm_services.api.schemas.feature_schemas.rag_schemas import RAGRequest, RAGResponse
from haici_algorithm_services.core.services.feature_services.rag_service import RAGService

router = APIRouter(prefix="/api/v1/feature/rag", tags=["RAG"])
service = RAGService()

@router.post("/query", response_model=RAGResponse)
async def rag_query(request: RAGRequest):
    result = await service.query(request)
    return result