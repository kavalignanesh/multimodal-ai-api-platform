
from fastapi import FastAPI

from app.core.config import settings
from app.db.database import Base, engine

# Import database models
from app.models.document import Document
from app.models.user import User

# Import API routers
from app.api.documents import router as document_router
from app.api.chat import router as chat_router
from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.api.voice import router as voice_router


# Create database tables
Base.metadata.create_all(bind=engine)


# Initialize FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "An API platform for AI-powered document, "
        "image, and voice services."
    ),
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)


# Register API routes
app.include_router(
    document_router,
    prefix="/api/v1/documents",
    tags=["Documents"]
)

app.include_router(
    chat_router,
    prefix="/api/v1/chat",
    tags=["AI Chat"]
)

app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["Authentication"]
)

app.include_router(
    users_router,
    prefix="/api/v1/users",
    tags=["Users"]
)

app.include_router(
    voice_router,
    prefix="/api/v1/voice",
    tags=["Voice"]
)


# Root endpoint
@app.get("/")
def home():
    return {
        "message": f"Welcome to {settings.APP_NAME}!",
        "status": "Running successfully",
        "version": settings.APP_VERSION
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": settings.APP_NAME
    }
