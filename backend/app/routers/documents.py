from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlmodel import Session, select

from app.agents.base import AgentContext
from app.agents.document_agent import DocumentReaderAgent
from app.config import Settings, get_settings
from app.core.dependencies import get_current_active_user
from app.database import get_session
from app.models.document import Document
from app.models.user import User
from app.schemas.documents import (
    DocumentQuestionRequest,
    DocumentQuestionResponse,
    DocumentResponse,
)
from app.services.document_service import extract_text_from_file, save_uploaded_file
from app.services.llm_service import LLMService

router = APIRouter(prefix="/documents", tags=["Documents & OCR"])


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> DocumentResponse:
    """Upload a PDF, DOCX, TXT, or Image file, extract its text, and store metadata in PostgreSQL."""
    saved_path, original_name, file_type = save_uploaded_file(file)
    try:
        extracted_text = extract_text_from_file(saved_path, file_type)
    except ValueError as exc:
        saved_path.unlink(missing_ok=True)
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc

    doc = Document(
        user_id=current_user.id,  # type: ignore[arg-type]
        filename=original_name,
        file_type=file_type,
        file_path=str(saved_path),
        extracted_text=extracted_text,
    )
    session.add(doc)
    session.commit()
    session.refresh(doc)

    preview = extracted_text[:300] + ("..." if len(extracted_text) > 300 else "")
    return DocumentResponse(
        id=doc.id,  # type: ignore[arg-type]
        filename=doc.filename,
        file_type=doc.file_type,
        extracted_preview=preview,
        summary=doc.summary,
        created_at=doc.created_at,
    )


@router.get("", response_model=list[DocumentResponse])
def list_my_documents(
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> list[DocumentResponse]:
    """List all documents uploaded by the authenticated user."""
    docs = session.exec(
        select(Document).where(Document.user_id == current_user.id).order_by(Document.created_at.desc())  # type: ignore[union-attr]
    ).all()
    results: list[DocumentResponse] = []
    for doc in docs:
        text = doc.extracted_text or ""
        preview = text[:300] + ("..." if len(text) > 300 else "")
        results.append(
            DocumentResponse(
                id=doc.id,  # type: ignore[arg-type]
                filename=doc.filename,
                file_type=doc.file_type,
                extracted_preview=preview,
                summary=doc.summary,
                created_at=doc.created_at,
            )
        )
    return results


@router.post("/{doc_id}/ask", response_model=DocumentQuestionResponse)
def ask_about_document(
    doc_id: int,
    payload: DocumentQuestionRequest,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> DocumentQuestionResponse:
    """Summarize or answer questions strictly from an uploaded document's extracted text."""
    doc = session.exec(
        select(Document).where(Document.id == doc_id, Document.user_id == current_user.id)
    ).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    agent = DocumentReaderAgent()
    llm_service = LLMService(settings)
    try:
        result = agent.run(
            AgentContext(
                message=payload.question,
                language=payload.language,
                provider=payload.provider,
                document_text=doc.extracted_text,
            ),
            llm_service,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    return DocumentQuestionResponse(
        document_id=doc.id,  # type: ignore[arg-type]
        filename=doc.filename,
        answer=result.reply,
        agent_used=result.agent_name,
        provider_used=result.provider_used,
        model_used=result.model_used,
    )


@router.delete("/{doc_id}")
def delete_document(
    doc_id: int,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> dict[str, str]:
    """Delete an uploaded document and its file on disk."""
    doc = session.exec(
        select(Document).where(Document.id == doc_id, Document.user_id == current_user.id)
    ).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

    Path(doc.file_path).unlink(missing_ok=True)
    session.delete(doc)
    session.commit()
    return {"message": "Document deleted successfully."}
