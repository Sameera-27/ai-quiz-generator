"""
Interactive Manual Demonstration Script for Phase 2: Embeddings & FAISS Vector Store.
"""

import os
import json
import sys
from reportlab.pdfgen import canvas
from ai_llm import (
    DocumentProcessor,
    EmbeddingEngine,
    FAISSVectorStore,
    UnsupportedFileTypeError,
)


def create_sample_study_material(filepath: str) -> str:
    """Generates a sample PDF study material on Renewable Energy if no custom file is provided."""
    c = canvas.Canvas(filepath)

    # Page 1: Solar Energy
    c.drawString(50, 750, "CHAPTER 1: SOLAR ENERGY SYSTEMS")
    c.drawString(50, 730, "Solar energy is radiant light and heat from the Sun harnessed using a range of technologies.")
    c.drawString(50, 710, "Photovoltaic (PV) systems convert light directly into electricity using semiconductor materials.")
    c.drawString(50, 690, "Solar thermal energy uses sunlight to generate high-temperature thermal heat for electricity or heating.")
    c.showPage()

    # Page 2: Wind Energy
    c.drawString(50, 750, "CHAPTER 2: WIND ENERGY AND TURBINES")
    c.drawString(50, 730, "Wind power harness kinetic energy of atmospheric airflow using wind turbines.")
    c.drawString(50, 710, "Horizontal-axis wind turbines (HAWT) are the most common commercial design with 3 blades.")
    c.drawString(50, 690, "Offshore wind farms capture stronger, more consistent ocean winds to generate utility scale power.")
    c.showPage()

    # Page 3: Hydroelectric Energy
    c.drawString(50, 750, "CHAPTER 3: HYDROELECTRIC POWER")
    c.drawString(50, 730, "Hydroelectric power uses gravitational force of falling or flowing water to turn hydro turbines.")
    c.drawString(50, 710, "Dams create large water reservoirs to control water flow and store potential energy for peak demand.")
    c.showPage()

    c.save()
    return filepath


def main():
    print("=" * 75)
    print("AI QUIZ GENERATOR — PHASE 2: EMBEDDINGS & FAISS VECTOR SEARCH DEMO")
    print("=" * 75)

    # 1. Ask for input file path or use default sample PDF
    default_pdf = os.path.join(os.path.dirname(__file__), "demo_renewable_energy.pdf")
    if not os.path.exists(default_pdf):
        create_sample_study_material(default_pdf)

    print("\nProvide a PDF, DOCX, or TXT study material file path.")
    print(f"Press ENTER to use default sample study material: [{os.path.basename(default_pdf)}]")
    user_input = input("File path > ").strip()

    file_path = user_input if user_input else default_pdf

    if not os.path.exists(file_path):
        print(f"Error: File not found at '{file_path}'. Exiting.")
        sys.exit(1)

    print(f"\n[Step 1] Processing Document via Phase 1 Pipeline: {os.path.basename(file_path)}...")
    processor = DocumentProcessor(chunk_size=300, chunk_overlap=40)

    try:
        doc, chunks = processor.process_file(file_path, document_id="doc_study_material")
    except UnsupportedFileTypeError as e:
        print(f"Error: {e}")
        sys.exit(1)

    print(f"-> Successfully loaded document into {len(doc.pages)} page(s) and {len(chunks)} chunk(s).")

    # 2. Generate Embeddings using Sentence Transformers
    print("\n[Step 2] Initializing Embedding Engine (model: sentence-transformers/all-MiniLM-L6-v2)...")
    embedder = EmbeddingEngine()
    print(f"-> Model loaded. Vector Dimension: {embedder.dimension}")

    print("-> Generating vector embeddings for chunks...")
    embeddings = embedder.embed_chunks(chunks)
    print(f"-> Generated embeddings tensor shape: {embeddings.shape}")

    # 3. Populate FAISS Vector Store
    print("\n[Step 3] Indexing embeddings into FAISS Vector Store...")
    vector_store = FAISSVectorStore(dimension=embedder.dimension)
    vector_store.add_chunks(chunks, embeddings)
    print(f"-> Indexed {vector_store.total_vectors} vector(s) into FAISS IndexFlatIP store.")

    # 4. Demonstrate Saving and Loading Index from disk
    store_dir = os.path.join(os.path.dirname(__file__), "vector_store_db")
    print(f"\n[Step 4] Demonstrating Vector Store Persistence -> Saving index to '{store_dir}'...")
    vector_store.save(store_dir)
    print("-> Index & chunk metadata saved to disk.")

    print(f"-> Loading vector store back from '{store_dir}'...")
    loaded_store = FAISSVectorStore.load(store_dir)
    print(f"-> Successfully loaded FAISS vector store! Total vectors: {loaded_store.total_vectors}")

    # 5. Interactive Query Loop
    print("\n" + "=" * 75)
    print("VECTOR SEARCH QUERY MODE")
    print("Type your question to search the vector store (e.g., 'What is solar thermal energy?').")
    print("Type 'exit' or 'quit' to stop.")
    print("=" * 75)

    default_queries = ["What is solar thermal energy?", "How do wind turbines generate power?"]
    query_counter = 0

    while True:
        default_q = default_queries[query_counter % len(default_queries)]
        print(f"\nEnter search query (Press ENTER for sample query: '{default_q}'):")
        try:
            query = input("Query > ").strip()
        except EOFError:
            break

        if query.lower() in ("exit", "quit"):
            print("Exiting search demo.")
            break

        if not query:
            query = default_q
            query_counter += 1

        print(f"\nSearching vector store for: \"{query}\"")
        query_vector = embedder.embed_query(query)
        search_results = loaded_store.search(query_vector, top_k=3)

        print(f"\nTop {len(search_results)} Matched Chunk(s):")
        print("-" * 75)

        for res in search_results:
            print(f"Rank #{res.rank} | Cosine Similarity Score: {res.score:.4f}")
            print(f"  Chunk ID  : {res.chunk.chunk_id}")
            print(f"  Source    : {res.chunk.source}")
            print(f"  Page      : {res.chunk.page}")
            print(f"  Metadata  : {json.dumps(res.chunk.metadata)}")
            print(f"  Text      :\n    {res.chunk.text}\n")

        print("-" * 75)

        # For non-interactive single run if standard input is closed
        if not sys.stdin.isatty():
            print("Non-interactive mode detected. Demonstration completed.")
            break


if __name__ == "__main__":
    main()
