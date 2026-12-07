
from app.services.vector_store import (
    store_document_chunks,
    search_document_chunks
)

sample_chunks = [
    "Python is a popular programming language used in AI and machine learning.",
    "FastAPI is a Python framework used to build REST APIs.",
    "ChromaDB is a vector database used for semantic search and RAG applications."
]

# Store sample chunks
result = store_document_chunks(
    document_id=999,
    filename="sample_test.txt",
    chunks=sample_chunks
)

print("Storage result:", result)

# Search for relevant information
search_results = search_document_chunks(
    query="Which database supports vector search?",
    n_results=2
)

print("\nSearch results:")

for document in search_results["documents"][0]:
    print("-", document)
