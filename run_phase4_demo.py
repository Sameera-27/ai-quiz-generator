"""
Phase 4 — RAG + LLM Quiz Generation Demonstration Script.
Integrates Phase 1 (Parsing), Phase 2 (FAISS Indexing), Phase 3 (RAG Retrieval),
and Phase 4 (Llama 3.2 3B via Ollama MCQ Generation).
"""

import os
import sys
from reportlab.pdfgen import canvas

from ai_llm import (
    DocumentProcessor,
    EmbeddingEngine,
    FAISSVectorStore,
    RAGRetriever,
    OllamaLLM,
    QuizGenerator,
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
    print("AI QUIZ GENERATOR — PHASE 4: RAG + LLM MCQ GENERATION DEMO")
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

    print(f"\n[1/4] Phase 1: Processing study material: {os.path.basename(target_path)}...")
    processor = DocumentProcessor(chunk_size=300, chunk_overlap=40)

    try:
        doc, chunks = processor.process_file(target_path, document_id="doc_phase4")
    except UnsupportedFileTypeError as e:
        print(f"\nError: {e}")
        sys.exit(1)

    print(f"      Loaded {len(doc.pages)} page(s), produced {len(chunks)} chunk(s).")

    print("[2/4] Phase 2: Generating embeddings & building FAISS Vector Store...")
    embedder = EmbeddingEngine()
    embeddings = embedder.embed_chunks(chunks)

    vector_store = FAISSVectorStore(dimension=embedder.dimension)
    vector_store.add_chunks(chunks, embeddings)

    print("[3/4] Phase 3: Initializing RAGRetriever...")
    retriever = RAGRetriever(vector_store=vector_store, embedder=embedder)

    print("[4/4] Phase 4: Initializing Llama 3.2 3B via Ollama...")
    try:
        llm = OllamaLLM(model_name="llama3.2:3b")
        generator = QuizGenerator(retriever=retriever, llm=llm)
        print("      Ollama LLM & QuizGenerator pipeline ready!")
    except Exception as e:
        print(f"\nError initializing Ollama LLM: {e}")
        sys.exit(1)

    print("\n" + "=" * 75)
    print("PHASE 4: RAG MCQ GENERATION MODE")
    print("Type a topic/question (e.g. 'What is sensible heat storage?') or 'exit' to quit.")
    print("=" * 75)

    default_queries = [
        "What is sensible heat storage?",
        "How do photovoltaic cells work?",
    ]
    query_idx = 0

    while True:
        default_q = default_queries[query_idx % len(default_queries)]
        print(f"\nEnter topic/query (Press ENTER for sample: '{default_q}'):")

        try:
            query_input = input("Topic/Query > ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting.")
            break

        if query_input.lower() in ("exit", "quit"):
            print("Exiting.")
            break

        query = query_input if query_input else default_q
        query_idx += 1

        print(f"\nGenerating MCQ for topic: \"{query}\"...")
        print("Retrieving context & querying Llama 3.2 3B (Ollama)... Please wait.")

        quiz_mcq = generator.generate_quiz(topic=query, top_k=3)

        print("\n" + "=" * 75)
        print(quiz_mcq.format_output())
        print("=" * 75)

        if not sys.stdin.isatty():
            print("Non-interactive execution completed successfully.")
            break


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
        sys.exit(0)
