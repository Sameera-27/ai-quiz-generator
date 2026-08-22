"""
FastAPI Backend API for AI Quiz Generator.
Exposes endpoints for document upload, FAISS indexing, status checks, and RAG MCQ generation.
"""

import os
import tempfile
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, File, UploadFile, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from ai_llm import (
    DocumentProcessor,
    EmbeddingEngine,
    FAISSVectorStore,
    RAGRetriever,
    OllamaLLM,
    QuizGenerator,
    QuizQuestion,
    UnsupportedFileTypeError,
    AIQuizGeneratorError,
)

# Initialize FastAPI App
app = FastAPI(
    title="AI Quiz Generator API",
    description="RAG + Llama 3.2 3B powered Multiple Choice Question Generator",
    version="1.0.0",
)

# Configure CORS for Frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global Pipeline State Container
class PipelineState:
    def __init__(self):
        self.processor = DocumentProcessor(chunk_size=300, chunk_overlap=40)
        self.embedder = EmbeddingEngine()
        self.vector_store = FAISSVectorStore(dimension=self.embedder.dimension)
        self.retriever = RAGRetriever(vector_store=self.vector_store, embedder=self.embedder)
        self.llm = OllamaLLM(model_name="llama3.2:3b")
        self.generator = QuizGenerator(retriever=self.retriever, llm=self.llm)
        self.uploaded_files: List[str] = []


state = PipelineState()


# Pydantic Schemas
class QuizRequest(BaseModel):
    topic: str = Field(..., example="Sensible heat storage", description="Topic or question to generate quiz for")
    top_k: int = Field(default=3, ge=1, le=10, description="Number of context chunks to retrieve")


class QuizResponse(BaseModel):
    question: str
    options: Dict[str, str]
    correct_answer: str
    explanation: str
    source: str


class UploadResponse(BaseModel):
    message: str
    filename: str
    document_id: str
    pages_count: int
    chunks_count: int
    total_indexed_chunks: int


class StatusResponse(BaseModel):
    status: str
    indexed_chunks: int
    uploaded_files: List[str]
    model_name: str


# Endpoints
@app.get("/", tags=["Health"])
@app.get("/api/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "AI Quiz Generator API", "version": "1.0.0"}


@app.get("/api/status", response_model=StatusResponse, tags=["Status"])
def get_status():
    return StatusResponse(
        status="ready",
        indexed_chunks=state.vector_store.size,
        uploaded_files=state.uploaded_files,
        model_name=state.llm.model_name,
    )


@app.post("/api/upload", response_model=UploadResponse, tags=["Document Processing"])
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a study document (PDF, DOCX, or TXT).
    Processes text, chunks content, computes embeddings, and indexes in FAISS vector store.
    """
    filename = file.filename or "uploaded_document"
    ext = os.path.splitext(filename)[1].lower()

    if ext not in [".pdf", ".docx", ".txt"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext}'. Only .pdf, .docx, and .txt files are supported.",
        )

    # Save temporary file
    temp_dir = tempfile.mkdtemp()
    temp_path = os.path.join(temp_dir, filename)

    try:
        content = await file.read()
        with open(temp_path, "wb") as f:
            f.write(content)

        # Phase 1: Load & Chunk
        doc_id = f"doc_{len(state.uploaded_files) + 1}"
        loaded_doc, chunks = state.processor.process_file(temp_path, document_id=doc_id)

        # Override chunk source to original filename
        for chunk in chunks:
            chunk.source = filename

        # Phase 2: Embed & Index in FAISS
        embeddings = state.embedder.embed_chunks(chunks)
        state.vector_store.add_chunks(chunks, embeddings)

        if filename not in state.uploaded_files:
            state.uploaded_files.append(filename)

        return UploadResponse(
            message="Document successfully processed and indexed into vector store.",
            filename=filename,
            document_id=doc_id,
            pages_count=len(loaded_doc.pages),
            chunks_count=len(chunks),
            total_indexed_chunks=state.vector_store.size,
        )

    except UnsupportedFileTypeError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to process document: {str(e)}")
    finally:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass


@app.post("/api/generate-quiz", response_model=QuizResponse, tags=["Quiz Generation"])
def generate_quiz_endpoint(request: QuizRequest):
    """
    Generate an MCQ quiz question for the requested topic using Phase 4 RAG pipeline.
    """
    if not request.topic or not request.topic.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Topic prompt cannot be empty.")

    if state.vector_store.size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No study materials indexed yet. Please upload a document first via /api/upload.",
        )

    try:
        quiz_question: QuizQuestion = state.generator.generate_quiz(
            topic=request.topic.strip(),
            top_k=request.top_k,
        )
        return QuizResponse(
            question=quiz_question.question,
            options=quiz_question.options,
            correct_answer=quiz_question.correct_answer,
            explanation=quiz_question.explanation,
            source=quiz_question.source,
        )
    except AIQuizGeneratorError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Quiz generation failed: {str(e)}")


@app.post("/api/reset", tags=["Management"])
def reset_vector_store():
    """Clears all indexed document chunks from vector store."""
    state.vector_store.clear()
    state.uploaded_files.clear()
    return {"message": "Vector store index and uploaded files cleared successfully."}
