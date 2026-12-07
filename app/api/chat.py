
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag_service import answer_question
from app.db.database import get_db
from app.models.document import Document
from app.models.user import User
from app.core.security import get_current_user

router = APIRouter()


@router.post("/query", response_model=ChatResponse)
def chat_query(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify document ownership when a document ID is provided
    if request.document_id is not None:
        document = (
            db.query(Document)
            .filter(
                Document.id == request.document_id,
                Document.user_id == current_user.id
            )
            .first()
        )

        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        if document.status != "processed":
            raise HTTPException(
                status_code=400,
                detail="Please process the document before asking questions."
            )

    try:
        return answer_question(
            question=request.question,
            user_id=current_user.id,
            document_id=request.document_id
        )

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error))

    except Exception as error:
        print("CHAT ERROR:", repr(error))
        raise HTTPException(
        status_code=500,
        detail=str(error)
    )
