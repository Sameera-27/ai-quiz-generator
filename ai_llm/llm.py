"""
Phase 4: LLM module integrating Ollama (Llama 3.2 3B) with RAG Retriever.
"""

import json
import re
import urllib.request
from typing import Dict, Any, List, Optional, Tuple
from pydantic import BaseModel, Field

from ai_llm.models import SearchResult
from ai_llm.retriever import RAGRetriever
from ai_llm.exceptions import AIQuizGeneratorError

try:
    import ollama
    HAS_OLLAMA_LIB = True
except ImportError:
    HAS_OLLAMA_LIB = False


class QuizQuestion(BaseModel):
    """
    Data model for a generated Multiple Choice Question.
    """
    question: str = Field(..., description="The multiple choice question text")
    options: Dict[str, str] = Field(
        ..., description="Dictionary mapping choice letters ('A', 'B', 'C', 'D') to text"
    )
    correct_answer: str = Field(
        ..., description="The key of the correct option ('A', 'B', 'C', or 'D')"
    )
    explanation: str = Field(..., description="Brief explanation of why the answer is correct")
    source: str = Field(default="N/A", description="Source document and page citation")

    def format_output(self) -> str:
        """Formats question matching expected Phase 4 output specifications."""
        opts_str = "\n".join([f"{key}. {val}" for key, val in sorted(self.options.items())])
        return (
            f"Question:\n{self.question}\n\n"
            f"{opts_str}\n\n"
            f"Correct Answer:\n{self.correct_answer}\n\n"
            f"Explanation:\n{self.explanation}\n\n"
            f"Source:\n{self.source}"
        )


class OllamaLLM:
    """
    Interface for local Ollama LLM execution using llama3.2:3b.
    """

    def __init__(
        self,
        model_name: str = "llama3.2:3b",
        host_url: str = "http://localhost:11434",
        timeout: int = 120,
    ):
        self.model_name = model_name
        self.host_url = host_url.rstrip("/")
        self.timeout = timeout

    def generate(self, prompt: str) -> str:
        """
        Generate text response from Ollama model.
        Tries python 'ollama' package first, falling back to direct HTTP API.
        """
        if HAS_OLLAMA_LIB:
            try:
                response = ollama.generate(
                    model=self.model_name,
                    prompt=prompt,
                    options={"temperature": 0.2},
                )
                if isinstance(response, dict) and "response" in response:
                    return response["response"]
                elif hasattr(response, "response"):
                    return getattr(response, "response")
            except Exception:
                # Fallback to direct HTTP API if python library call fails
                pass

        # Direct HTTP API fallback
        endpoint = f"{self.host_url}/api/generate"
        payload = json.dumps({
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.2},
        }).encode("utf-8")

        req = urllib.request.Request(
            endpoint,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as res:
                body = res.read().decode("utf-8")
                data = json.loads(body)
                return data.get("response", "")
        except Exception as e:
            raise AIQuizGeneratorError(f"Failed to communicate with Ollama ({self.model_name}): {str(e)}")


def parse_and_validate_mcq(llm_raw_response: str) -> Tuple[bool, Dict[str, Any], str]:
    """
    Parses LLM text output into structured components and validates requirements:
    - Question exists
    - Exactly 4 options (A, B, C, D)
    - Correct answer exists (A, B, C, or D)
    - Explanation exists

    Returns:
        Tuple of (is_valid: bool, parsed_dict: Dict, error_message: str)
    """
    raw = llm_raw_response.strip()
    
    question = ""
    options = {}
    correct_answer = ""
    explanation = ""

    # Parse Question
    q_match = re.search(r"Question:\s*(.*?)(?=\n\s*[A-D][\.\)]|\n\s*Correct Answer:|\Z)", raw, re.DOTALL | re.IGNORECASE)
    if q_match:
        question = q_match.group(1).strip()
    else:
        # Fallback regex for first line if prefix omitted
        lines = raw.splitlines()
        if lines:
            question = lines[0].replace("Question:", "").strip()

    # Parse Options A, B, C, D
    opt_matches = re.findall(r"(?:^|\n)\s*([A-D])[\.\)]\s*(.*?)(?=\n\s*[A-D][\.\)]|\n\s*Correct Answer:|\n\s*Explanation:|\Z)", raw, re.DOTALL)
    for opt_key, opt_val in opt_matches:
        clean_val = opt_val.strip()
        # Remove trailing answer text if captured
        clean_val = re.sub(r"\n\s*Correct Answer:.*", "", clean_val, flags=re.DOTALL | re.IGNORECASE).strip()
        options[opt_key.upper()] = clean_val

    # Parse Correct Answer
    ans_match = re.search(r"Correct Answer:\s*([A-D])", raw, re.IGNORECASE)
    if ans_match:
        correct_answer = ans_match.group(1).upper()
    else:
        # Fallback search for lone A/B/C/D line
        ans_alt = re.search(r"(?:^|\n)\s*Answer:\s*([A-D])", raw, re.IGNORECASE)
        if ans_alt:
            correct_answer = ans_alt.group(1).upper()

    # Parse Explanation
    exp_match = re.search(r"Explanation:\s*(.*)", raw, re.DOTALL | re.IGNORECASE)
    if exp_match:
        explanation = exp_match.group(1).strip()

    # Basic Validation Checks
    errors = []
    if not question:
        errors.append("Question missing")
    if len(options) != 4 or set(options.keys()) != {"A", "B", "C", "D"}:
        errors.append(f"Expected 4 options (A, B, C, D), got {len(options)} options: {list(options.keys())}")
    if not correct_answer or correct_answer not in options:
        errors.append(f"Correct answer missing or invalid: '{correct_answer}'")
    if not explanation:
        errors.append("Explanation missing")

    is_valid = len(errors) == 0
    parsed_data = {
        "question": question,
        "options": options,
        "correct_answer": correct_answer,
        "explanation": explanation,
    }
    err_msg = "; ".join(errors) if errors else ""

    return is_valid, parsed_data, err_msg


class QuizGenerator:
    """
    Phase 4 RAG Generation Pipeline:
    1. Retrieves relevant chunks via RAGRetriever.
    2. Builds formatted context from retrieved chunks.
    3. Prompts Llama 3.2 3B via Ollama.
    4. Parses & validates output into QuizQuestion.
    """

    SYSTEM_PROMPT_TEMPLATE = """You are an expert AI quiz creator. Generate ONE multiple-choice question (MCQ) based strictly on the provided study context.

CRITICAL CONSTRAINTS:
1. Use ONLY the supplied retrieved context below. Do NOT invent facts or use outside knowledge.
2. Generate ONE question relevant to the topic: "{topic}".
3. Provide EXACTLY 4 options: A, B, C, and D.
4. Clearly state the Correct Answer (A, B, C, or D).
5. Provide a short explanation citing facts from the context.
6. Strictly adhere to the following output format:

Question:
[Insert question text here]

A. [Option A]
B. [Option B]
C. [Option C]
D. [Option D]

Correct Answer:
[Single Letter: A, B, C, or D]

Explanation:
[Insert concise explanation here]

---
CONTEXT:
{context}
---
"""

    def __init__(
        self,
        retriever: RAGRetriever,
        llm: Optional[OllamaLLM] = None,
    ):
        self.retriever = retriever
        self.llm = llm if llm is not None else OllamaLLM()

    def generate_quiz(self, topic: str, top_k: int = 3) -> QuizQuestion:
        """
        Execute Phase 4 RAG Generation pipeline for a given topic.

        Args:
            topic: User query or topic (e.g. "What is sensible heat storage?")
            top_k: Number of relevant context chunks to retrieve (default: 3)

        Returns:
            QuizQuestion instance containing question, 4 options, correct answer, explanation, and source.
        """
        # 1. Retrieve relevant chunks using Phase 3
        search_results: List[SearchResult] = self.retriever.retrieve(query=topic, top_k=top_k)

        if not search_results:
            return QuizQuestion(
                question=f"No relevant study material found for topic: '{topic}'",
                options={"A": "N/A", "B": "N/A", "C": "N/A", "D": "N/A"},
                correct_answer="A",
                explanation="Retrieval returned 0 chunks from vector store.",
                source="None",
            )

        # 2. Build context string and source citations
        context_parts = []
        sources = []
        for res in search_results:
            chunk = res.chunk
            page_info = f"Page {chunk.page}" if chunk.page is not None else "Page N/A"
            source_str = f"{chunk.source}, {page_info}"
            if source_str not in sources:
                sources.append(source_str)
            context_parts.append(f"[Source: {source_str}]\n{chunk.text}")

        context_text = "\n\n".join(context_parts)
        primary_source = "; ".join(sources)

        # 3. Construct prompt & send to Llama 3.2 3B
        prompt = self.SYSTEM_PROMPT_TEMPLATE.format(topic=topic, context=context_text)

        raw_llm_response = self.llm.generate(prompt)

        # 4. Parse & validate LLM output
        is_valid, parsed_dict, err_msg = parse_and_validate_mcq(raw_llm_response)

        if not is_valid:
            # Clean fallback handling if LLM output is malformed
            return QuizQuestion(
                question=parsed_dict.get("question") or f"Question on {topic}",
                options=parsed_dict.get("options") if len(parsed_dict.get("options", {})) == 4 else {
                    "A": "Option A", "B": "Option B", "C": "Option C", "D": "Option D"
                },
                correct_answer=parsed_dict.get("correct_answer") if parsed_dict.get("correct_answer") in ("A", "B", "C", "D") else "A",
                explanation=f"Generated answer (Validation note: {err_msg})\nRaw output:\n{raw_llm_response.strip()}",
                source=primary_source,
            )

        # 5. Return validated QuizQuestion
        return QuizQuestion(
            question=parsed_dict["question"],
            options=parsed_dict["options"],
            correct_answer=parsed_dict["correct_answer"],
            explanation=parsed_dict["explanation"],
            source=primary_source,
        )
