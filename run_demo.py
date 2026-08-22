"""
Runnable demonstration script for Phase 1 - Document Processing and Chunking.
"""

import os
import json
import docx
from reportlab.pdfgen import canvas
from ai_llm import DocumentProcessor, UnsupportedFileTypeError


def create_demo_files(demo_dir: str):
    """Creates sample PDF, DOCX, and TXT files for the demonstration."""
    os.makedirs(demo_dir, exist_ok=True)

    # 1. TXT File
    txt_path = os.path.join(demo_dir, "operating_systems_notes.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(
            "OPERATING SYSTEMS LECTURE NOTES\n\n\n"
            "Chapter 1: Process Management\n"
            "A process is a program in execution. It includes program counter, stack, and data section.\n\n"
            "Process States:\n"
            "1. New: The process is being created.\n"
            "2. Running: Instructions are being executed.\n"
            "3. Waiting: Process is waiting for some event (I/O completion).\n"
            "4. Ready: Process is waiting to be assigned to a processor.\n"
            "5. Terminated: Process has finished execution.\n"
        )

    # 2. DOCX File
    docx_path = os.path.join(demo_dir, "database_systems_summary.docx")
    doc = docx.Document()
    doc.add_heading("Database Systems & Normalization", level=1)
    doc.add_paragraph(
        "Database normalization is the process of structuring a relational database in accordance with "
        "a series of normal forms to reduce data redundancy and improve data integrity."
    )
    doc.add_heading("Normal Forms", level=2)
    t = doc.add_table(rows=4, cols=2)
    t.cell(0, 0).text = "Normal Form"
    t.cell(0, 1).text = "Requirement"
    t.cell(1, 0).text = "1NF"
    t.cell(1, 1).text = "Atomic values, no repeating groups"
    t.cell(2, 0).text = "2NF"
    t.cell(2, 1).text = "In 1NF and no partial dependencies on primary key"
    t.cell(3, 0).text = "3NF"
    t.cell(3, 1).text = "In 2NF and no transitive dependencies"
    doc.save(docx_path)

    # 3. PDF File
    pdf_path = os.path.join(demo_dir, "machine_learning_handout.pdf")
    c = canvas.Canvas(pdf_path)
    c.drawString(50, 750, "Page 1: Supervised vs Unsupervised Learning in Machine Learning.")
    c.drawString(50, 730, "Supervised learning utilizes labeled training data.")
    c.showPage()
    c.drawString(50, 750, "Page 2: Evaluation Metrics for Machine Learning Models.")
    c.drawString(50, 730, "Common metrics include Accuracy, Precision, Recall, and F1-Score.")
    c.showPage()
    c.save()

    # 4. Unsupported file
    unsupported_path = os.path.join(demo_dir, "audio_lecture.mp3")
    with open(unsupported_path, "w") as f:
        f.write("dummy audio content")

    return [txt_path, docx_path, pdf_path, unsupported_path]


def main():
    print("=" * 70)
    print("AI QUIZ GENERATOR — PHASE 1: DOCUMENT PROCESSING & CHUNKING DEMO")
    print("=" * 70)

    demo_dir = os.path.join(os.path.dirname(__file__), "demo_files")
    sample_files = create_demo_files(demo_dir)

    processor = DocumentProcessor(chunk_size=250, chunk_overlap=30)

    for file_path in sample_files:
        filename = os.path.basename(file_path)
        print(f"\n--- Processing File: {filename} ---")
        try:
            doc, chunks = processor.process_file(file_path, document_id=f"doc_{filename.split('.')[0]}")

            print(f"Loaded Document ID : {doc.document_id}")
            print(f"File Type          : {doc.file_type}")
            print(f"Total Pages/Blocks : {len(doc.pages)}")
            print(f"Generated Chunks   : {len(chunks)}")
            print("-" * 50)

            for i, chunk in enumerate(chunks, start=1):
                print(f"\n[Chunk {i}/{len(chunks)}]")
                print(f"  Chunk ID  : {chunk.chunk_id}")
                print(f"  Page      : {chunk.page}")
                print(f"  Metadata  : {json.dumps(chunk.metadata, indent=2)}")
                print(f"  Text      :\n    {chunk.text}")

        except UnsupportedFileTypeError as e:
            print(f"EXPECTED CATCH [Unsupported File Type]: {e}")
        except Exception as e:
            print(f"ERROR processing file: {e}")

    print("\n" + "=" * 70)
    print("DEMO COMPLETED SUCCESSFULLY!")
    print("=" * 70)


if __name__ == "__main__":
    main()
