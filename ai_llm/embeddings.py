"""
Sentence Transformers embedding engine module.
"""

from typing import List, Union
import numpy as np
from sentence_transformers import SentenceTransformer
from ai_llm.models import DocumentChunk


class EmbeddingEngine:
    """
    Generates dense vector embeddings for document chunks and query strings
    using Sentence Transformers. Default model: sentence-transformers/all-MiniLM-L6-v2.
    """

    DEFAULT_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

    def __init__(self, model_name: str = DEFAULT_MODEL_NAME, device: str = None):
        """
        Initialize SentenceTransformer embedding model.

        Args:
            model_name: HuggingFace model identifier or local path.
            device: Computing device ('cpu', 'cuda', etc.). Defaults to auto-detect.
        """
        self.model_name = model_name
        self.model = SentenceTransformer(model_name, device=device)

    @property
    def dimension(self) -> int:
        """Returns vector embedding dimension size (384 for all-MiniLM-L6-v2)."""
        if hasattr(self.model, "get_embedding_dimension"):
            return self.model.get_embedding_dimension()
        return self.model.get_sentence_embedding_dimension()

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        Generate float32 L2-normalized embeddings for a list of text strings.

        Args:
            texts: List of text strings.

        Returns:
            2D numpy array of shape (N, dimension) with float32 values.
        """
        if not texts:
            return np.empty((0, self.dimension), dtype=np.float32)

        # encode returns numpy array float32 when convert_to_numpy=True
        embeddings = self.model.encode(
            texts,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True,  # Normalizing to unit length enables cosine distance via Inner Product
        )
        return embeddings.astype(np.float32)

    def embed_chunks(self, chunks: List[DocumentChunk]) -> np.ndarray:
        """
        Generate embeddings for a list of DocumentChunk objects.

        Args:
            chunks: List of DocumentChunk instances.

        Returns:
            2D numpy array of shape (N, dimension).
        """
        texts = [chunk.text for chunk in chunks]
        return self.embed_texts(texts)

    def embed_query(self, query: str) -> np.ndarray:
        """
        Generate embedding vector for a user query string.

        Args:
            query: User text query.

        Returns:
            2D numpy array of shape (1, dimension).
        """
        if not query or not query.strip():
            raise ValueError("Query string cannot be empty.")

        embedding = self.model.encode(
            [query.strip()],
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )
        return embedding.astype(np.float32)
