# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Streamlit (Python web UI layered over the existing LangGraph + Gemini + Tavily pipeline in `research_agent.py`)

## Users

An individual researcher or developer running local, evidence-backed deep-dive queries on technical or general topics and reading the synthesized report in a browser.

## Product Purpose

Turn a single natural-language research question into a citation-grounded report backed by live web sources and structured evidence extraction.

## Positioning

Unlike generic chat interfaces that answer from memory or dump raw search links, every factual claim in the report is tied to numbered source summaries (`[S1]`, `[S2]`) extracted from fetched web pages.

## Operating Context

- Local Streamlit web app launched from the workspace (`streamlit run app.py`) alongside the existing CLI entrypoint (`python research_agent.py`).
- Stateless per-run execution with the current result displayed in Streamlit.
- Crisp daylight studio environment for focused, long-form reading.

## Capabilities and Constraints

- Confirmed workflow: Plan search queries → Tavily search → Gemini source summarization → citation-grounded Markdown report.
- Report-first minimalist reader layout: prompt bar and focused reading view lead; sources remain secondary and accessible without cluttering the report.
- Must preserve CLI compatibility in `research_agent.py` and keep secrets in `.env`.

## Product Principles

1. **Report first:** The synthesized, cited report is the primary artifact; pipeline metadata and source details support it quietly.
2. **Earned trust:** Every claim remains traceable to fetched URLs and extracted claims.
3. **Focused 4-step pipeline:** Planning, retrieval, evidence extraction, and synthesis run linearly with no unnecessary loops.
4. **Crisp daylight clarity:** Restrained slate/blue studio surfaces, comfortable 65–75ch reading measure, and clear state feedback without decorative noise.
