from sqlmodel import Session, select

from app.models.document import Document


def _chunk_text(text: str, chunk_size: int = 600, overlap: int = 100) -> list[str]:
    """Split document text into overlapping chunks for retrieval."""
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += max(chunk_size - overlap, 1)
    return chunks


def retrieve_relevant_context(
    session: Session,
    user_id: int,
    query: str,
    top_k: int = 3,
) -> str | None:
    """
    Retrieve the most relevant text chunks from the user's uploaded documents
    using keyword overlap scoring (lightweight RAG over PostgreSQL).
    """
    docs = session.exec(select(Document).where(Document.user_id == user_id)).all()
    if not docs:
        return None

    query_terms = {term.strip().lower() for term in query.split() if len(term.strip()) > 2}
    scored_chunks: list[tuple[int, str, str]] = []

    for doc in docs:
        if not doc.extracted_text:
            continue
        for chunk in _chunk_text(doc.extracted_text):
            chunk_lower = chunk.lower()
            score = sum(1 for term in query_terms if term in chunk_lower)
            if score > 0:
                scored_chunks.append((score, doc.filename, chunk))

    if not scored_chunks:
        return None

    scored_chunks.sort(key=lambda item: item[0], reverse=True)
    top_chunks = scored_chunks[:top_k]
    formatted = [f"[Source: {fname}]\n{txt}" for _, fname, txt in top_chunks]
    return "\n\n---\n\n".join(formatted)
