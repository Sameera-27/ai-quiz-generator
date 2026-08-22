"""
DOCX Document Loader preserving structure and metadata.
"""

import os
from typing import Optional
import docx
from ai_llm.loaders.base import BaseDocumentLoader
from ai_llm.models import LoadedDocument, DocumentPage
from ai_llm.exceptions import DocumentLoadError


class DOCXLoader(BaseDocumentLoader):
    """
    Loader for Microsoft Word (.docx) documents using python-docx.
    Extracts body text, headings, and table data.
    """

    def load(self, file_path: str, document_id: Optional[str] = None) -> LoadedDocument:
        self._validate_file_exists(file_path)
        doc_id = self._generate_document_id(file_path, document_id)
        file_name = os.path.basename(file_path)

        try:
            doc = docx.Document(file_path)
            extracted_elements = []

            # 1. Paragraphs (headings, body text, bullet lists)
            for p in doc.paragraphs:
                p_text = p.text.strip()
                if p_text:
                    extracted_elements.append(p_text)

            # 2. Tables text
            for table in doc.tables:
                for row in table.rows:
                    row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if row_cells:
                        extracted_elements.append(" | ".join(row_cells))

            full_extracted_text = "\n\n".join(extracted_elements)

            # DOCX does not have page boundaries natively; wrap in a single page (page 1)
            pages = [
                DocumentPage(
                    page_number=1,
                    text=full_extracted_text,
                    metadata={
                        "source": file_name,
                        "page_number": 1,
                        "total_pages": 1,
                        "total_paragraphs": len(doc.paragraphs),
                        "total_tables": len(doc.tables),
                    },
                )
            ]

            doc_metadata = {
                "source": file_name,
                "file_path": os.path.abspath(file_path),
                "total_pages": 1,
                "total_paragraphs": len(doc.paragraphs),
                "total_tables": len(doc.tables),
                "file_size_bytes": os.path.getsize(file_path),
            }

            # Extract core doc properties if present
            if hasattr(doc, "core_properties"):
                props = doc.core_properties
                if props.title:
                    doc_metadata["title"] = props.title
                if props.author:
                    doc_metadata["author"] = props.author

            return LoadedDocument(
                document_id=doc_id,
                source=file_name,
                file_type="docx",
                pages=pages,
                metadata=doc_metadata,
            )

        except Exception as e:
            if isinstance(e, DocumentLoadError):
                raise e
            raise DocumentLoadError(f"Failed to load DOCX file '{file_path}': {str(e)}") from e
