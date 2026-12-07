# Multimodal AI API Platform

An API-first backend platform that provides AI-powered document processing, image text extraction, Retrieval-Augmented Generation (RAG), and voice interaction through REST APIs.

Built using **FastAPI, Python, SQLAlchemy, ChromaDB, Ollama, and Faster-Whisper**, with JWT authentication, automated testing, and Docker deployment.

## Key Features

- **JWT Authentication:** Secure user registration, login, and token-based authentication.
- **Document Processing:** Upload and process PDF documents.
- **Image Text Extraction:** Extract text from PNG, JPG, and JPEG images using Tesseract OCR.
- **Retrieval-Augmented Generation (RAG):** Retrieve relevant document content and generate context-aware answers.
- **Local LLM Integration:** Generate AI responses using Ollama.
- **Vector Database:** Store and retrieve document embeddings using ChromaDB.
- **Voice Transcription:** Convert audio into text using Faster-Whisper.
- **Voice-Based AI Chat:** Ask questions through audio and receive AI-generated responses.
- **User Data Isolation:** Restrict document access to the authenticated owner.
- **Upload Security:** File extension and signature checks, with upload size limits.
- **Docker Support:** Containerized deployment.
- **Automated Testing:** Pytest-based API and security tests.

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.11 |
| Backend | FastAPI |
| API Documentation | Swagger UI |
| Authentication | JWT, OAuth2 |
| Database | SQLite, SQLAlchemy |
| Vector Database | ChromaDB |
| LLM | Ollama, Llama 3.2 |
| Document Processing | PyMuPDF |
| Image Processing | Pillow, Tesseract OCR |
| Speech Recognition | Faster-Whisper |
| Testing | Pytest, HTTPX |
| Containerization | Docker, Docker Compose |

## System Architecture

```text
                 Client Applications
                         |
                         v
                  FastAPI REST API
                         |
              JWT Authentication
                         |
          +--------------+--------------+
          |              |              |
          v              v              v
      Documents       AI Chat       Voice API
          |              |              |
          v              v              v
    PDF / Image       RAG Service    Faster-Whisper
     Processing           |              |
          |               |              |
          v               v              |
      Text Chunking   ChromaDB             |
          |               |              |
          +---------------+--------------+
                          |
                          v
                    Ollama LLM
                          |
                          v
                   AI Response

              SQLite Database
              User and Document Data
```

## Project Structure

```text
multimodal-ai-api-platform/
│
├── app/
│   ├── api/
│   │   ├── auth.py
│   │   ├── chat.py
│   │   ├── documents.py
│   │   ├── users.py
│   │   └── voice.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   │
│   ├── db/
│   │   └── database.py
│   │
│   ├── models/
│   │   ├── document.py
│   │   └── user.py
│   │
│   ├── schemas/
│   │   ├── auth.py
│   │   └── chat.py
│   │
│   └── services/
│       ├── document_processing.py
│       ├── image_processing.py
│       ├── ollama_service.py
│       ├── pdf_service.py
│       ├── rag_service.py
│       ├── security.py
│       ├── text_chunking.py
│       ├── vector_store.py
│       └── voice_processing.py
│
├── tests/
├── uploads/
├── audio_uploads/
├── chroma_db/
├── data/
│
├── main.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
├── .env.example
├── .gitignore
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/multimodal-ai-api-platform.git

cd multimodal-ai-api-platform
```

### 2. Create a Python environment

```bash
conda create -n multimodal-api python=3.11 -y

conda activate multimodal-api
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

Configure:

- Application name and version
- Secret key
- JWT algorithm and token expiration
- Database URL
- Ollama URL and model name

Generate a secure secret key before running the application.

### 5. Install and configure external services

Install and configure:

- Ollama with the `llama3.2:1b` model.
- Tesseract OCR for image text extraction.
- FFmpeg for audio processing.

### 6. Run the application

```bash
uvicorn main:app --reload
```

The API will be available at:

`http://localhost:8000`

## API Documentation

FastAPI automatically generates interactive API documentation.

| Endpoint | Description |
|---|---|
| `/` | Application welcome endpoint |
| `/health` | Health check |
| `/docs` | Swagger UI |
| `/api/v1/auth/register` | Register a user |
| `/api/v1/auth/login` | Authenticate and obtain JWT |
| `/api/v1/users/me` | Retrieve authenticated user profile |
| `/api/v1/documents/upload` | Upload a document |
| `/api/v1/documents/` | List user documents |
| `/api/v1/documents/{id}/process` | Process a document |
| `/api/v1/documents/{id}` | Delete a document |
| `/api/v1/chat/query` | Ask document-related questions |
| `/api/v1/voice/transcribe` | Transcribe audio |
| `/api/v1/voice/chat` | Ask questions using voice |

**Authentication:** Protected endpoints require a valid Bearer JWT access token.

## Docker Deployment

Build and start the application:

```bash
docker compose up -d --build
```

Check running containers:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs -f api
```

Stop the application:

```bash
docker compose down
```

## Running Tests

Run the complete automated test suite:

```bash
python -m pytest
```

The current test suite contains **29 passing tests**, covering authentication, document upload security, voice upload security, and API access controls.

## Security Features

- JWT-based authentication.
- Password hashing.
- User-specific document access.
- Protected API endpoints.
- Upload size restrictions.
- File extension and signature validation.
- Environment-based secret management.

## Future Enhancements

- Rate limiting and advanced API protection.
- PostgreSQL database support.
- Cloud storage integration.
- Background document-processing tasks.
- Streaming AI responses.
- Advanced multimodal model integration.
- CI/CD automation.
- Production monitoring and logging.

## Author

**Gnanesh Kavali**

B.Tech – Electronics and Communication Engineering

GitHub: https://github.com/kavalignanesh

LinkedIn: https://www.linkedin.com/in/gnaneshkavali/
## API Documentation

The platform provides interactive API documentation through Swagger UI.

### Documents API
![Documents API](docs/api-docs-documents.png)

### Authentication, AI Chat, Users and Voice APIs
![Other API Endpoints](docs/api-docs-auth-chat-voice.png)