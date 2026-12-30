from fastapi import APIRouter
from pydantic import BaseModel, Field

from processing.ingestion import sync_documents
from search.qa import get_answer

router = APIRouter()


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1)


@router.post("/ask")
def ask(request: AskRequest):
    return get_answer(request.question)


@router.post("/sync-drive")
def sync_drive():
    return sync_documents()
