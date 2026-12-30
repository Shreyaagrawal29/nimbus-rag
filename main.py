from fastapi import FastAPI
from api.routes import router

app = FastAPI(
    title="Nimbus RAG API",
    description="AI-powered company knowledge assistant using Google Drive and RAG.",
    version="1.0.0"
)

app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok"}
