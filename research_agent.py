import os
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from tavily import TavilyClient

from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


# Structured outputs
class SearchPlan(BaseModel):
    search_queries: list[str] = Field(
        description="High-quality web search queries."
    )


class SourceSummary(BaseModel):
    key_claims: list[str]
    useful_for: str
    reliability_notes: str



# LangGraph state
class ResearchState(TypedDict, total=False):
    question: str
    search_queries: list[str]
    raw_sources: list[dict]
    source_summaries: list[dict]
    final_report: str


# Models and clients
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
MAX_RESULTS_PER_QUERY = 3
MAX_SOURCE_CHARS = 4000

google_api_key = (
    os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY") or ""
).strip()
if not google_api_key:
    raise RuntimeError(
        "GOOGLE_API_KEY (or GEMINI_API_KEY) is not set. "
        "Add it to .env or export it before running."
    )

llm = ChatGoogleGenerativeAI(
    model=MODEL_NAME,
    api_key=google_api_key,
    retries=2,
    timeout=60,
)

planner_llm = llm.with_structured_output(SearchPlan)
summary_llm = llm.with_structured_output(SourceSummary)

tavily_api_key = (os.getenv("TAVILY_API_KEY") or "").strip()
if not tavily_api_key:
    raise RuntimeError(
        "TAVILY_API_KEY is not set. Add it to .env or export it before running."
    )

tavily = TavilyClient(api_key=tavily_api_key)


def _extract_text(response: object) -> str:
    """Return plain text from an LLM response message."""
    text = getattr(response, "text", None)
    if text is not None:
        return str(text)
    content = getattr(response, "content", response)
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [
            block if isinstance(block, str) else block.get("text", "")
            for block in content
            if isinstance(block, str)
            or (isinstance(block, dict) and block.get("type") == "text")
        ]
        return "".join(str(part) for part in parts)
    return str(content)


def _format_evidence(source_summaries: list[dict]) -> str:
    """Format source summaries into numbered evidence blocks for prompts."""
    if not source_summaries:
        return "No external sources were retrieved."
    return "\n\n".join(
        f"""
Source ID: S{i}
Title: {summary['title']}
URL: {summary['url']}
Claims: {summary['key_claims']}
Usefulness: {summary['useful_for']}
Reliability notes: {summary['reliability_notes']}
"""
        for i, summary in enumerate(source_summaries, start=1)
    )


# Graph nodes
def plan_research(state: ResearchState) -> dict:
    print("[1/4] Planning research...")
    prompt = f"""
You are a research planner.

User question:
{state['question']}

Generate 3 to 5 precise web search queries that will find primary
sources, official documentation, academic papers, government data, or
reputable reporting.

Avoid redundant queries. Prefer queries that can be answered with evidence.
"""

    plan = planner_llm.invoke(prompt)

    return {"search_queries": plan.search_queries}


def _run_search(query: str) -> tuple[str, list[dict]]:
    response = tavily.search(
        query=query,
        search_depth="advanced",
        max_results=MAX_RESULTS_PER_QUERY,
        include_answer=False,
    )
    return query, response.get("results") or []


def search_sources(state: ResearchState) -> dict:

    queries = state["search_queries"]
    if not queries:
        return {"raw_sources": []}

    print(f"[2/4] Searching {len(queries)} queries...")
    all_sources = []

    for query in queries:
        query, results = _run_search(query)
        for result in results:
            all_sources.append(
                {
                    "query": query,
                    "title": result.get("title") or "",
                    "url": result.get("url") or "",
                    "content": (result.get("content") or "")[:MAX_SOURCE_CHARS],
                }
            )

    # Deduplicate by URL.
    unique_sources = {}
    for source in all_sources:
        if source["url"]:
            unique_sources[source["url"]] = source

    print(f"[2/4] Found {len(unique_sources)} unique sources.")
    return {
        "raw_sources": list(unique_sources.values())
    }


def summarize_sources(state: ResearchState) -> dict:
    raw_sources = state.get("raw_sources", [])
    if not raw_sources:
        return {"source_summaries": []}

    print(f"[3/4] Summarizing {len(raw_sources)} sources...")
    summaries = []
    errors = []

    for source in raw_sources:
        prompt = f"""
You are a source analyst.

Research question:
{state["question"]}

Source title:
{source["title"]}

Source URL:
{source["url"]}

Source text:
{source["content"]}

Extract only claims supported by the source text. Do not invent facts.
Explain what this source is useful for and mention reliability limitations.
"""
        try:
            summary = summary_llm.invoke(prompt)
        except Exception as exc:
            errors.append(exc)
            continue

        if summary is not None:
            # Keep source metadata from the search result rather than relying
            # on the model to reproduce it.
            summary_data = summary.model_dump()
            summary_data["url"] = source["url"]
            summary_data["title"] = source["title"]
            summaries.append(summary_data)

    if errors and not summaries:
        raise errors[0]
    if errors:
        print(
            f"[3/4] Skipped {len(errors)} source(s) due to errors "
            f"(e.g. {type(errors[0]).__name__})."
        )

    return {
        "source_summaries": summaries
    }


def write_report(state: ResearchState) -> dict:
    """Write a report using only the collected source summaries."""

    print("[4/4] Writing report...")
    evidence = _format_evidence(state.get("source_summaries", []))

    prompt = f"""
You are a careful research writer.

User question:
{state["question"]}

Research evidence:
{evidence}

Write a concise, well-structured report with:

1. A direct answer
2. Important findings
3. Areas of agreement and disagreement
4. Limitations
5. A source list

Every factual claim must include one or more source markers such as [S1]
or [S2]. Do not cite a source for a claim that it does not support.
Do not add facts that are absent from the evidence.
"""

    response = llm.invoke(prompt)
    report = _extract_text(response)

    return {
        "final_report": report
    }



builder = StateGraph(ResearchState)

builder.add_node("plan", plan_research)
builder.add_node("search", search_sources)
builder.add_node("summarize", summarize_sources)
builder.add_node("write", write_report)

builder.add_edge(START, "plan")
builder.add_edge("plan", "search")
builder.add_edge("search", "summarize")
builder.add_edge("summarize", "write")
builder.add_edge("write", END)

research_graph = builder.compile()



if __name__ == "__main__":
    question = input("What would you like to research? ").strip()
    if not question:
        raise SystemExit("Please enter a research question.")

    result = research_graph.invoke({"question": question})

    if "final_report" not in result:
        raise RuntimeError(
            "The research graph completed without producing a final report."
        )

    print("\n" + "=" * 80)
    print(result["final_report"])
