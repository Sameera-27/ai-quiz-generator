"""
Phase 3 — RAG Retrieval Demonstration Script.
"""

import os
import sys
from reportlab.pdfgen import canvas
from ai_llm import (
    DocumentProcessor,
    EmbeddingEngine,
    FAISSVectorStore,
    RAGRetriever,
    UnsupportedFileTypeError,
)


def create_demo_pdf_file(filepath: str) -> str:
    """Generates a demo PDF study material with Thermal Energy Storage & Solar notes."""
    c = canvas.Canvas(filepath)

    # Page 1: Thermal Energy Storage & Sensible Heat
    c.drawString(50, 750, "CHAPTER 1: THERMAL ENERGY STORAGE SYSTEMS")
    c.drawString(50, 730, "Thermal energy storage technologies store heat or cold for later utilization.")
    c.drawString(50, 710, "Sensible heat storage stores thermal energy by raising the temperature of a solid or liquid medium.")
    c.drawString(50, 690, "Common sensible heat materials include liquid water, rock beds, molten salt, and concrete.")
    c.drawString(50, 670, "Latent heat storage absorbs or releases thermal energy during phase change transitions.")
    c.showPage()

    # Page 2: Photovoltaic & Wind Power
    c.drawString(50, 750, "CHAPTER 2: PHOTOVOLTAIC & WIND POWER GENERATION")
    c.drawString(50, 730, "Photovoltaic cells convert solar photons directly into direct current electricity using semiconductor layers.")
    c.drawString(50, 710, "Wind energy turbines convert kinetic mechanical energy of atmospheric airflow into electrical grid power.")
    c.showPage()

    c.save()
    return filepath


def main():
    print("=" * 75)
    print("AI QUIZ GENERATOR — PHASE 3: RAG RETRIEVAL DEMO")
    print("=" * 75)

    default_pdf = os.path.join(os.path.dirname(__file__), "demo_renewable_energy.pdf")
    create_demo_pdf_file(default_pdf)

    print("\nEnter path to your PDF, DOCX, or TXT study material file.")
    print(f"Press ENTER to use default file: [{os.path.basename(default_pdf)}]")

    try:
        user_file = input("File path > ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
        sys.exit(0)

    target_path = user_file if user_file else default_pdf

    if not os.path.exists(target_path):
        print(f"\nError: File not found at '{target_path}'. Exiting.")
        sys.exit(1)

    print(f"\n[1/3] Processing study material: {os.path.basename(target_path)}...")
    processor = DocumentProcessor(chunk_size=300, chunk_overlap=40)

    try:
        doc, chunks = processor.process_file(target_path, document_id="doc_phase3")
    except UnsupportedFileTypeError as e:
        print(f"\nError: {e}")
        sys.exit(1)

    print(f"      Loaded {len(doc.pages)} page(s), produced {len(chunks)} chunk(s).")

    print("[2/3] Generating vector embeddings (sentence-transformers/all-MiniLM-L6-v2)...")
    embedder = EmbeddingEngine()
    embeddings = embedder.embed_chunks(chunks)

    print("[3/3] Building FAISS Vector Store index and initializing RAGRetriever...")
    vector_store = FAISSVectorStore(dimension=embedder.dimension)
    vector_store.add_chunks(chunks, embeddings)

    retriever = RAGRetriever(vector_store=vector_store, embedder=embedder)
    print("      RAGRetriever ready!")

    print("\n" + "=" * 75)
    print("RAG RETRIEVAL QUERY MODE")
    print("Type a question (e.g. 'What is sensible heat storage?') or 'exit' to quit.")
    print("=" * 75)

    default_queries = [
        "What is sensible heat storage?",
        "How do photovoltaic cells work?",
    ]
    query_idx = 0

    while True:
        default_q = default_queries[query_idx % len(default_queries)]
        print(f"\nEnter question (Press ENTER for sample: '{default_q}'):")

        try:
            query_input = input("Question > ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting search.")
            break

        if query_input.lower() in ("exit", "quit"):
            print("Exiting search.")
            break

        query = query_input if query_input else default_q
        query_idx += 1

        print(f"\nSearching for: \"{query}\"")
        results = retriever.retrieve(query=query, top_k=3)

        print(f"\nResults ({len(results)} chunks returned):")
        print("-" * 75)

        for res in results:
            page_str = f"Page {res.chunk.page}" if res.chunk.page else "Page N/A"
            print(f"{res.rank}. [{page_str}] (Similarity Score: {res.score:.4f})")
            print(f"   Source   : {res.chunk.source}")
            print(f"   Chunk ID : {res.chunk.chunk_id}")
            print(f"   Content  :")
            for line in res.chunk.text.splitlines():
                print(f"     {line}")
            print()

        print("-" * 75)

        if not sys.stdin.isatty():
            print("Non-interactive terminal execution finished.")
            break


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
        sys.exit(0)
