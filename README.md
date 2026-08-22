# AI Quiz Generator — AI/LLM Pipeline (`ai-llm` branch)

This repository branch (`ai-llm`) contains the complete AI/RAG/LLM pipeline for the AI Quiz Generator hackathon project.

---

## Phase 1 — Document Processing + Chunking

Phase 1 establishes the foundational document processing pipeline. It loads study materials (`.pdf`, `.docx`, `.txt`), cleans raw text, and splits documents into page-aware text chunks with rich metadata.

### Architecture Overview

```
Input File (.pdf / .docx / .txt)
         ↓
DocumentLoaderFactory
         ↓
Specific Loader (PDFLoader / DOCXLoader / TXTLoader)
         ↓
LoadedDocument (Page structure & document metadata)
         ↓
TextCleaner (Whitespace, newlines, control char normalization)
         ↓
DocumentChunker (RecursiveCharacterTextSplitter)
         ↓
List[DocumentChunk] (Page attribution, chunk_id, source, document_id metadata)
```

---

## Key Components

### 1. Data Models (`ai_llm/models.py`)
- **`DocumentPage`**: Holds text and 1-indexed page metadata for each extracted page.
- **`LoadedDocument`**: Contains document ID, file type, metadata, and list of `DocumentPage` items.
- **`DocumentChunk`**: Page-aware text chunk formatted for vector embeddings in Phase 2.

### 2. Document Loaders (`ai_llm/loaders/`)
- **`PDFLoader`**: Uses `pypdf` to extract text page-by-page, preserving 1-indexed page numbers.
- **`DOCXLoader`**: Uses `python-docx` to extract text from paragraphs and table cells.
- **`TXTLoader`**: Reads `.txt` files with multi-encoding fallback (`utf-8`, `latin-1`, `cp1252`).
- **`DocumentLoaderFactory`**: Automatic dispatcher based on file extensions (`.pdf`, `.docx`, `.txt`). Raises `UnsupportedFileTypeError` for unsupported file types.

### 3. Text Cleaner (`ai_llm/cleaner.py`)
- **`TextCleaner`**: Normalizes whitespace, trims excessive newlines, and strips non-printable control characters while preserving mathematical formulas, bullet points, and study material meaning.

### 4. Configurable Chunker (`ai_llm/chunker.py`)
- **`DocumentChunker`**: Wraps `RecursiveCharacterTextSplitter` with configurable `chunk_size` and `chunk_overlap`. Preserves page numbers and chunk metadata:
  ```json
  {
    "document_id": "doc_123",
    "source": "renewable_energy.pdf",
    "page": 4,
    "chunk_id": "doc_123_chunk_004",
    "chunk_index": 4,
    "chunk_size": 245
  }
  ```

### 5. High-Level Pipeline (`ai_llm/pipeline.py`)
- **`DocumentProcessor`**: Orchestrates loading, cleaning, and chunking into a simple Python API:
  ```python
  from ai_llm import DocumentProcessor

  processor = DocumentProcessor(chunk_size=1000, chunk_overlap=200)
  document, chunks = processor.process_file("study_notes.pdf", document_id="doc_001")
  ```

---

## Installation & Running Tests

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Demonstration Script
```bash
python run_demo.py
```

### 3. Run Pytest Suite
```bash
pytest tests/ -v
```
