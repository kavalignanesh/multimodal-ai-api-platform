
import chromadb

client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="document_chunks",
    metadata={"hnsw:space": "cosine"}
)


def store_document_chunks(
    document_id: int,
    user_id: int,
    filename: str,
    chunks: list[str]
) -> dict:

    if not chunks:
        raise ValueError("No document chunks provided.")

    ids = [
        f"doc_{document_id}_chunk_{index}"
        for index in range(len(chunks))
    ]

    metadatas = [
        {
            "document_id": document_id,
            "user_id": user_id,
            "filename": filename,
            "chunk_index": index
        }
        for index in range(len(chunks))
    ]

    collection.upsert(
        ids=ids,
        documents=chunks,
        metadatas=metadatas
    )

    return {
        "document_id": document_id,
        "stored_chunks": len(chunks)
    }


def search_document_chunks(
    query: str,
    user_id: int,
    document_id: int | None = None,
    n_results: int = 5
) -> dict:

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    where_filter = {"user_id": user_id}

    if document_id is not None:
        where_filter = {
            "$and": [
                {"user_id": user_id},
                {"document_id": document_id}
            ]
        }

    # Retrieve only chunks belonging to this user.
    results = collection.get(
        where=where_filter,
        include=["metadatas"]
    )

    total_chunks = len(results.get("ids", []))

    if total_chunks == 0:
        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    return collection.query(
        query_texts=[query],
        n_results=min(n_results, total_chunks),
        where=where_filter
    )


def delete_document_chunks(document_id: int) -> dict:

    collection.delete(
        where={"document_id": document_id}
    )

    return {
        "document_id": document_id,
        "message": "Document vectors deleted successfully."
    }
