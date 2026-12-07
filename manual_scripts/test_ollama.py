
from app.services.ollama_service import generate_response

prompt = "Explain what a REST API is in simple words."

try:
    answer = generate_response(prompt)

    print("Ollama integration successful!")
    print("\nAI Response:\n")
    print(answer)

except RuntimeError as error:
    print(error)
