from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.chat import router as chat_router
from app.api.documents import router as document_router

app = FastAPI(title="Hotel AI Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router, prefix="/api", tags=["Chat"])
app.include_router(document_router, prefix="/api/documents", tags=["Documents"])


@app.get("/")
def home():
    return {"message": "Hotel AI Assistant API running"}


@app.get("/health")
def health():
    return {"status": "ok"}
