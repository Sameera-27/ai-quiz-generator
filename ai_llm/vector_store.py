"""
FAISS Vector Store module for vector indexing, similarity search, and persistence.
"""

import os
import pickle
from typing import List, Dict, Optional
import numpy as np
import faiss
from ai_llm.models import DocumentChunk, SearchResult
from ai_llm.exceptions import AIQuizGeneratorError


class FAISSVectorStore:
    """
    FAISS-backed vector store managing dense vector indexing, similarity search,
    vector-to-chunk metadata mapping, and persistence (save/load).
    """

    def __init__(self, dimension: int):
        """
        Initialize FAISS vector store.

        Args:
            dimension: Dimension of embedding vectors (e.g. 384).
        """
        self.dimension = dimension
        # IndexFlatIP (Inner Product) computes exact Cosine Similarity for normalized unit vectors
        self.index = faiss.IndexFlatIP(dimension)
        # Maps integer position in FAISS index (0, 1, 2, ...) to DocumentChunk object
        self.chunk_map: Dict[int, DocumentChunk] = {}

    @property
    def total_vectors(self) -> int:
        """Returns total number of vectors currently stored in the FAISS index."""
        return self.index.ntotal

    @property
    def size(self) -> int:
        """Alias for total_vectors."""
        return self.index.ntotal

    def clear(self) -> None:
        """Resets the FAISS index and clears chunk metadata mapping."""
        self.index = faiss.IndexFlatIP(self.dimension)
        self.chunk_map.clear()


    def add_chunks(self, chunks: List[DocumentChunk], embeddings: np.ndarray) -> None:
        """
        Add document chunks and their vector embeddings to the FAISS index.

        Args:
            chunks: List of DocumentChunk instances corresponding to embeddings.
            embeddings: 2D numpy array of shape (N, dimension) float32.
        """
        if not chunks or len(chunks) == 0:
            return

        if len(chunks) != len(embeddings):
            raise ValueError(
                f"Mismatch between number of chunks ({len(chunks)}) and embeddings ({len(embeddings)})"
            )

        if embeddings.shape[1] != self.dimension:
            raise ValueError(
                f"Embedding dimension ({embeddings.shape[1]}) does not match store dimension ({self.dimension})"
            )

        start_idx = self.index.ntotal

        # Convert to float32 contiguous array for FAISS safety
        embeddings_f32 = np.ascontiguousarray(embeddings, dtype=np.float32)
        self.index.add(embeddings_f32)

        for offset, chunk in enumerate(chunks):
            vector_idx = start_idx + offset
            self.chunk_map[vector_idx] = chunk

    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[SearchResult]:
        """
        Perform vector similarity search for a query embedding.

        Args:
            query_embedding: 2D numpy array of shape (1, dimension) float32.
            top_k: Number of nearest top matches to return.

        Returns:
            List of SearchResult objects containing matched DocumentChunk, similarity score, and rank.
        """
        if self.index.ntotal == 0:
            return []

        # Ensure top_k does not exceed available vectors
        actual_k = min(top_k, self.index.ntotal)

        query_f32 = np.ascontiguousarray(query_embedding, dtype=np.float32)
        if query_f32.ndim == 1:
            query_f32 = np.expand_dims(query_f32, axis=0)

        # FAISS search returns similarity scores and vector indices
        scores, indices = self.index.search(query_f32, actual_k)

        results: List[SearchResult] = []
        for rank, (score, idx) in enumerate(zip(scores[0], indices[0]), start=1):
            if idx == -1 or idx not in self.chunk_map:
                continue
            matched_chunk = self.chunk_map[idx]
            # FAISS IndexFlatIP scores for normalized vectors are Cosine Similarity [-1.0, 1.0]
            # Bound score to range [0.0, 1.0] for clear presentation
            bounded_score = float(max(0.0, min(1.0, float(score))))

            results.append(
                SearchResult(
                    chunk=matched_chunk,
                    score=bounded_score,
                    rank=rank,
                )
            )

        return results

    def save(self, dir_path: str) -> None:
        """
        Save FAISS index and chunk metadata mapping to a directory on disk.

        Args:
            dir_path: Output directory path.
        """
        os.makedirs(dir_path, exist_ok=True)
        index_file = os.path.join(dir_path, "index.faiss")
        meta_file = os.path.join(dir_path, "metadata.pkl")

        # Write FAISS index
        faiss.write_index(self.index, index_file)

        # Write metadata mapping
        payload = {
            "dimension": self.dimension,
            "chunk_map": self.chunk_map,
        }
        with open(meta_file, "wb") as f:
            pickle.dump(payload, f)

    @classmethod
    def load(cls, dir_path: str) -> "FAISSVectorStore":
        """
        Load FAISS index and chunk metadata mapping from disk.

        Args:
            dir_path: Input directory path containing index.faiss and metadata.pkl.

        Returns:
            Restored FAISSVectorStore instance.
        """
        index_file = os.path.join(dir_path, "index.faiss")
        meta_file = os.path.join(dir_path, "metadata.pkl")

        if not os.path.exists(index_file) or not os.path.exists(meta_file):
            raise AIQuizGeneratorError(
                f"Cannot load vector store. Required files missing in '{dir_path}'"
            )

        with open(meta_file, "rb") as f:
            payload = pickle.load(f)

        dimension = payload["dimension"]
        store = cls(dimension=dimension)
        store.index = faiss.read_index(index_file)
        store.chunk_map = payload["chunk_map"]

        return store
