"""
RAG Retriever component integrating EmbeddingEngine and FAISSVectorStore.
"""

from typing import List, Optional
from ai_llm.embeddings import EmbeddingEngine
from ai_llm.vector_store import FAISSVectorStore
from ai_llm.models import SearchResult


class RAGRetriever:
    """
    High-level RAG Retriever component. Converts a user question into a dense
    vector embedding and retrieves top-k relevant DocumentChunk matches from FAISSVectorStore.
    """

    def __init__(
        self,
        vector_store: FAISSVectorStore,
        embedder: Optional[EmbeddingEngine] = None,
    ):
        """
        Initialize RAGRetriever.

        Args:
            vector_store: Instantiated FAISSVectorStore holding document vector index.
            embedder: Optional EmbeddingEngine instance. Instantiated if not provided.
        """
        self.vector_store = vector_store
        self.embedder = embedder if embedder is not None else EmbeddingEngine()

    def retrieve(self, query: str, top_k: int = 5) -> List[SearchResult]:
        """
        Retrieve the top-k most relevant study material chunks for a user question.

        Args:
            query: User question string (e.g., "What is sensible heat storage?").
            top_k: Maximum number of relevant chunks to return (default: 5).

        Returns:
            List of SearchResult objects containing matched DocumentChunk, similarity score, and rank.
        """
        if not query or not query.strip():
            return []

        # Convert question string to L2-normalized 384-d vector embedding
        query_embedding = self.embedder.embed_query(query.strip())

        # Perform nearest neighbor vector similarity search in FAISS
        results = self.vector_store.search(query_embedding=query_embedding, top_k=top_k)

        return results
