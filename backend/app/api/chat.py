import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from app.config import ConfigurationError
from app.rag.retriever import retrieve_context
from app.services.llm_service import generate_answer

router = APIRouter()
logger = logging.getLogger(__name__)


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)

    @field_validator("question")
    @classmethod
    def strip_question(cls, question: str) -> str:
        question = question.strip()
        if len(question) < 2:
            raise ValueError("Question must contain at least 2 non-whitespace characters.")
        return question


@router.post("/chat")
def chat(request: ChatRequest):
    try:
        context = retrieve_context(request.question)
        if not context.strip():
            return {
                "question": request.question,
                "context": "",
                "answer": "I couldn't find relevant information in the uploaded hotel documents.",
            }

        answer = generate_answer(request.question, context)
        return {
            "question": request.question,
            "context": context,
            "answer": answer,
        }
    except ConfigurationError as exc:
        logger.warning("Chat service configuration is incomplete: %s", exc)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Chat processing failed")
        raise HTTPException(
            status_code=500,
            detail="Unable to process the question. Check the backend logs for details.",
        ) from exc
