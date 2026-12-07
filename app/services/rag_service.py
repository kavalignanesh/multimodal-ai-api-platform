
from app.services.vector_store import search_document_chunks
from app.services.ollama_service import generate_response


def answer_question(
    question: str,
    user_id: int,
    document_id: int | None = None
) -> dict:

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    results = search_document_chunks(
        query=question,
        user_id=user_id,
        document_id=document_id,
        n_results=5
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    if not documents:
        return {
            "question": question,
            "answer": "No relevant document content was found.",
            "sources": []
        }

    retrieved_chunks = []

    for chunk, metadata in zip(documents, metadatas):
        retrieved_chunks.append({
            "content": chunk,
            "filename": metadata.get("filename"),
            "document_id": metadata.get("document_id"),
            "chunk_index": metadata.get("chunk_index")
        })

    context = "\n\n".join(
        [
            f"Source: {item['filename']}\n{item['content']}"
            for item in retrieved_chunks
        ]
    )

    prompt = f"""
You are a helpful AI document assistant.

Answer the user's question using only the provided document context.

Instructions:
1. Give clear and accurate answers.
2. Do not invent information.
3. If the answer is not available in the context, say so.
4. Keep the response relevant to the question.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    answer = generate_response(prompt)

    sources = [
        {
            "filename": item["filename"],
            "document_id": item["document_id"],
            "chunk_index": item["chunk_index"]
        }
        for item in retrieved_chunks
    ]

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }
