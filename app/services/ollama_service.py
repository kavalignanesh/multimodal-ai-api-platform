
import os
import requests

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434/api/generate"
)

MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3.2:1b")


def generate_response(prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=180
        )

        response.raise_for_status()

        return response.json().get("response", "").strip()

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Ollama connection failed: {error}"
        ) from error
