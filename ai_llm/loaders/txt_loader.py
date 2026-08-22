"""
Text Document Loader handling standard .txt files with multi-encoding fallback.
"""

import os
from typing import Optional
from ai_llm.loaders.base import BaseDocumentLoader
from ai_llm.models import LoadedDocument, DocumentPage
from ai_llm.exceptions import DocumentLoadError


class TXTLoader(BaseDocumentLoader):
    """
    Loader for Plain Text (.txt) files. Gracefully handles various text encodings.
    """

    SUPPORTED_ENCODINGS = ["utf-8", "utf-8-sig", "latin-1", "cp1252"]

    def load(self, file_path: str, document_id: Optional[str] = None) -> LoadedDocument:
        self._validate_file_exists(file_path)
        doc_id = self._generate_document_id(file_path, document_id)
        file_name = os.path.basename(file_path)

        content = None
        used_encoding = None

        for encoding in self.SUPPORTED_ENCODINGS:
            try:
                with open(file_path, "r", encoding=encoding) as f:
                    content = f.read()
                used_encoding = encoding
                break
            except (UnicodeDecodeError, UnicodeError):
                continue

        if content is None:
            raise DocumentLoadError(
                f"Could not decode TXT file '{file_path}'. "
                f"Tried encodings: {', '.join(self.SUPPORTED_ENCODINGS)}"
            )

        pages = [
            DocumentPage(
                page_number=1,
                text=content,
                metadata={
                    "source": file_name,
                    "page_number": 1,
                    "total_pages": 1,
                    "encoding": used_encoding,
                },
            )
        ]

        doc_metadata = {
            "source": file_name,
            "file_path": os.path.abspath(file_path),
            "total_pages": 1,
            "encoding": used_encoding,
            "file_size_bytes": os.path.getsize(file_path),
        }

        return LoadedDocument(
            document_id=doc_id,
            source=file_name,
            file_type="txt",
            pages=pages,
            metadata=doc_metadata,
        )
