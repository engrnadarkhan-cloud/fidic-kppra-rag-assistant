import json
from typing import Dict, List

from groq import Groq

import config
from retriever import HybridRetriever


class ContractRAGEngine:
    """Orchestrates Query Routing, Hybrid Retrieval, Corrective Grading, and Grounded Synthesis."""

    def __init__(self, api_key: str, retriever: HybridRetriever) -> None:
        if not api_key or not api_key.strip():
            raise ValueError("Missing GROQ_API_KEY.")
        self.client = Groq(api_key=api_key.strip())
        self.retriever = retriever

    def _route_and_expand_query(
        self, user_query: str, user_doc_scope: str
    ) -> Dict[str, str]:
        """Step 1: Translates plain language into legal terms and resolves document filter."""
        try:
            response = self.client.chat.completions.create(
                model=config.FAST_ROUTER_MODEL,
                temperature=0.0,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": config.QUERY_ROUTER_PROMPT},
                    {"role": "user", "content": user_query},
                ],
            )
            parsed = json.loads(response.choices[0].message.content)
            detected = parsed.get("detected_doc", "ALL")
            if detected not in {"FIDIC_1992", "KPPRA_2014", "ALL"}:
                detected = "ALL"

            final_doc_filter = (
                detected if user_doc_scope == "ALL" else user_doc_scope
            )
            return {
                "doc_filter": final_doc_filter,
                "english_query": parsed.get("english_query", user_query),
                "legal_keywords": parsed.get("legal_keywords", ""),
            }
        except Exception:
            return {
                "doc_filter": user_doc_scope,
                "english_query": user_query,
                "legal_keywords": "",
            }

    def _grade_chunks_corrective(
        self, english_query: str, candidates: List[Dict]
    ) -> List[Dict]:
        """Step 3: Corrective RAG relevance filter acting as a circuit breaker against noise."""
        if not candidates:
            return []

        formatted_candidates = "\n\n".join(
            [
                f"[{idx}] {c['doc_name']} | {c['ref_no']} ({c['title']}):\n{c['text']}"
                for idx, c in enumerate(candidates)
            ]
        )

        try:
            response = self.client.chat.completions.create(
                model=config.FAST_ROUTER_MODEL,
                temperature=0.0,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": config.CORRECTIVE_GRADER_PROMPT},
                    {
                        "role": "user",
                        "content": f"USER QUERY: {english_query}\n\nCANDIDATE EXCERPTS:\n{formatted_candidates}",
                    },
                ],
            )
            parsed = json.loads(response.choices[0].message.content)
            valid_ids = [
                int(i)
                for i in parsed.get("relevant_indices", [])
                if isinstance(i, int) and 0 <= i < len(candidates)
            ][: config.TOP_K_VERIFIED]
            return [candidates[i] for i in valid_ids]
        except Exception:
            return candidates[:2]

    def _generate_grounded_response(
        self, user_query: str, mode: str, verified_chunks: List[Dict]
    ) -> str:
        """Step 4: Synthesizes structured clause-backed response strictly from verified context."""
        if not verified_chunks:
            return (
                "Information not found in the indexed FIDIC Red Book (1992) or "
                "KPPRA Rules (2014) knowledge base. Please refine your query or "
                "check the applicable Particular Conditions."
            )

        context_blocks = "\n\n---\n\n".join(
            [
                f"DOCUMENT: {c['doc_name']}\n"
                f"REFERENCE: {c['ref_no']} — {c['title']}\n"
                f"VERBATIM TEXT:\n{c['text']}"
                for c in verified_chunks
            ]
        )

        user_prompt = (
            f"MODE: {mode}\n"
            f"USER QUERY: {user_query}\n\n"
            f"VERIFIED CONTEXT EXCERPTS:\n{context_blocks}"
        )

        response = self.client.chat.completions.create(
            model=config.GENERATOR_MODEL,
            temperature=0.1,
            messages=[
                {"role": "system", "content": config.FINAL_GENERATOR_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.choices[0].message.content.strip()

    def run_pipeline(
        self, user_query: str, mode: str, user_doc_scope: str = "ALL"
    ) -> Dict:
        """Executes the full 4-stage Hybrid Corrective RAG pipeline."""
        routing = self._route_and_expand_query(user_query, user_doc_scope)
        candidates = self.retriever.search(
            query=routing["english_query"],
            legal_keywords=routing["legal_keywords"],
            doc_filter=routing["doc_filter"],
        )
        verified_chunks = self._grade_chunks_corrective(
            routing["english_query"], candidates
        )
        final_answer = self._generate_grounded_response(
            user_query=user_query, mode=mode, verified_chunks=verified_chunks
        )

        return {
            "answer": final_answer,
            "verified_chunks": verified_chunks,
            "routing": routing,
            "found": len(verified_chunks) > 0,
        }