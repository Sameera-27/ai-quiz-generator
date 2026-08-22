"""
PDF Document Loader preserving page-level structure and metadata.
"""

import os
from typing import Optional
from pypdf import PdfReader
from ai_llm.loaders.base import BaseDocumentLoader
from ai_llm.models import LoadedDocument, DocumentPage
from ai_llm.exceptions import DocumentLoadError


class PDFLoader(BaseDocumentLoader):
    """
    Loader for PDF (.pdf) documents. Uses `pypdf` to extract text
    page-by-page and record 1-indexed page metadata.
    """

    def load(self, file_path: str, document_id: Optional[str] = None) -> LoadedDocument:
        self._validate_file_exists(file_path)
        doc_id = self._generate_document_id(file_path, document_id)
        file_name = os.path.basename(file_path)

        try:
            reader = PdfReader(file_path)
            pages = []
            total_pages = len(reader.pages)

            for idx, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text() or ""
                page_meta = {
                    "source": file_name,
                    "page_number": idx,
                    "total_pages": total_pages,
                }
                pages.append(
                    DocumentPage(
                        page_number=idx,
                        text=page_text,
                        metadata=page_meta,
                    )
                )

            doc_metadata = {
                "source": file_name,
                "file_path": os.path.abspath(file_path),
                "total_pages": total_pages,
                "file_size_bytes": os.path.getsize(file_path),
            }

            # If PDF document info is present (e.g. title, author)
            if reader.metadata:
                if reader.metadata.title:
                    doc_metadata["title"] = reader.metadata.title
                if reader.metadata.author:
                    doc_metadata["author"] = reader.metadata.author

            return LoadedDocument(
                document_id=doc_id,
                source=file_name,
                file_type="pdf",
                pages=pages,
                metadata=doc_metadata,
            )

        except Exception as e:
            if isinstance(e, DocumentLoadError):
                raise e
            raise DocumentLoadError(f"Failed to load PDF file '{file_path}': {str(e)}") from e
