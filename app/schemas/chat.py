
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=2000
    )

    document_id: int | None = None


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: list[dict]
