"""
AI LLM Module for AI Quiz Generator.
Phase 1: Document Processing, Cleaning, and Chunking.
Phase 2: Sentence Transformers Embeddings & FAISS Vector Store.
Phase 3: RAG Retrieval Component.
Phase 4: Ollama Llama 3.2 3B RAG Quiz Generator Pipeline.
"""

from ai_llm.models import DocumentChunk, DocumentPage, LoadedDocument, SearchResult
from ai_llm.cleaner import TextCleaner
from ai_llm.chunker import DocumentChunker
from ai_llm.pipeline import DocumentProcessor
from ai_llm.loaders import DocumentLoaderFactory
from ai_llm.embeddings import EmbeddingEngine
from ai_llm.vector_store import FAISSVectorStore
from ai_llm.retriever import RAGRetriever
from ai_llm.llm import QuizQuestion, OllamaLLM, QuizGenerator, parse_and_validate_mcq
from ai_llm.exceptions import (
    AIQuizGeneratorError,
    DocumentLoadError,
    UnsupportedFileTypeError,
    TextProcessingError,
)

__all__ = [
    "DocumentPage",
    "LoadedDocument",
    "DocumentChunk",
    "SearchResult",
    "TextCleaner",
    "DocumentChunker",
    "DocumentProcessor",
    "DocumentLoaderFactory",
    "EmbeddingEngine",
    "FAISSVectorStore",
    "RAGRetriever",
    "QuizQuestion",
    "OllamaLLM",
    "QuizGenerator",
    "parse_and_validate_mcq",
    "AIQuizGeneratorError",
    "DocumentLoadError",
    "UnsupportedFileTypeError",
    "TextProcessingError",
]

