from __future__ import annotations

import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

try:
    from .model.analyzer import TextAnalyzer
except ImportError:
    from model.analyzer import TextAnalyzer

load_dotenv()

analyzer = TextAnalyzer()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title="AI NLP Metin Analizi API",
    description="Metin duygu analizi, kelime sayımı ve anahtar kelime çıkarımı.",
    version="1.0.0",
    lifespan=lifespan,
)

allowed_origins = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "*").split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TextRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=10_000)


@app.get("/health")
def health():
    return {"status": "ok", "service": "nlp-backend"}


@app.post("/api/analyze")
def analyze(request: TextRequest):
    try:
        return analyzer.analyze(request.text)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Metin analiz edilirken beklenmeyen bir hata oluştu.") from exc
