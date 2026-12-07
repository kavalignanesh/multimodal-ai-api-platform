
from app.services.rag_service import answer_question

try:
    result = answer_question(
        question="What information is available in my uploaded document?"
    )

    print("\nRAG ENGINE TEST")
    print("-------------------------")

    print("\nQuestion:")
    print(result["question"])

    print("\nAI Answer:")
    print(result["answer"])

    print("\nRetrieved Sources:")

    for source in result["sources"]:
        print(source)

except Exception as error:
    print("RAG test failed:", error)
