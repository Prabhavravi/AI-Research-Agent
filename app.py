import html
from urllib.parse import urlparse

import streamlit as st


st.set_page_config(
    page_title="Research Agent",
    page_icon=":material/manage_search:",
    layout="wide",
    initial_sidebar_state="collapsed",
)


CUSTOM_CSS = """
<style>
:root {
    --bg-canvas: #F8FAFC;
    --bg-surface: #FFFFFF;
    --bg-subtle: #F1F5F9;
    --border-hairline: #E2E8F0;
    --border-strong: #CBD5E1;
    --ink-primary: #0F172A;
    --ink-secondary: #475569;
    --ink-muted: #64748B;
    --accent: #2563EB;
    --accent-hover: #1D4ED8;
    --accent-tint: #EFF6FF;
    --accent-border: #BFDBFE;
    --success-bg: #ECFDF5;
    --success-ink: #065F46;
    --success-border: #A7F3D0;
}

::selection {
    background: #DBEAFE;
    color: #0F172A;
}

::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: var(--bg-canvas);
}

::-webkit-scrollbar-thumb {
    background: #CBD5E1;
    border-radius: 999px;
}

::-webkit-scrollbar-thumb:hover {
    background: #94A3B8;
}

html, body, [class*="css"] {
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: var(--ink-primary);
}

.stApp {
    background-color: var(--bg-canvas);
}

/* Constrain main workspace to an editorial reading measure */
.main .block-container {
    max-width: 820px;
    padding-top: 2.25rem;
    padding-bottom: 4.5rem;
}

/* Sidebar refinement */
section[data-testid="stSidebar"] {
    background-color: var(--bg-subtle);
    border-right: 1px solid var(--border-hairline);
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem;
}

/* Typography scale */
h1.app-title {
    font-size: 1.625rem;
    font-weight: 650;
    letter-spacing: -0.025em;
    line-height: 1.25;
    color: var(--ink-primary);
    margin: 0 0 0.35rem 0;
}

p.app-subtitle {
    font-size: 0.95rem;
    color: var(--ink-secondary);
    line-height: 1.5;
    margin: 0 0 1.25rem 0;
}

h2.doc-title {
    font-size: 1.5rem;
    font-weight: 650;
    letter-spacing: -0.02em;
    line-height: 1.3;
    color: var(--ink-primary);
    margin: 0.25rem 0 0.5rem 0;
}

.meta-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.84rem;
    color: var(--ink-secondary);
    font-variant-numeric: tabular-nums;
    margin-bottom: 1.15rem;
}

.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.15rem 0.6rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 550;
    line-height: 1.4;
}

.status-pill--final {
    background: var(--success-bg);
    color: var(--success-ink);
    border: 1px solid var(--success-border);
}

/* Input & button polish */
div[data-testid="stForm"] {
    background: var(--bg-surface);
    border: 1px solid var(--border-hairline);
    border-radius: 14px;
    padding: 0.85rem 1rem 0.95rem 1rem;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
}

div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea {
    background: var(--bg-surface);
    border: 1px solid var(--border-strong);
    border-radius: 10px;
    color: var(--ink-primary);
    font-size: 0.95rem;
    transition: border-color 160ms cubic-bezier(0.16, 1, 0.3, 1),
                box-shadow 160ms cubic-bezier(0.16, 1, 0.3, 1);
}

div[data-testid="stTextInput"] input:focus,
div[data-testid="stTextArea"] textarea:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.14);
}

.stButton > button,
.stDownloadButton > button {
    border-radius: 10px;
    font-weight: 550;
    font-size: 0.875rem;
    transition: background-color 160ms cubic-bezier(0.16, 1, 0.3, 1),
                border-color 160ms cubic-bezier(0.16, 1, 0.3, 1),
                color 160ms cubic-bezier(0.16, 1, 0.3, 1);
}

.stButton > button:focus-visible,
.stDownloadButton > button:focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 2px;
}

/* Tabs */
button[data-baseweb="tab"] {
    font-size: 0.88rem;
    font-weight: 550;
    color: var(--ink-secondary);
    padding-top: 0.55rem;
    padding-bottom: 0.55rem;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: var(--accent);
}

/* Bordered reading sheet */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--bg-surface);
    border-color: var(--border-hairline);
    border-radius: 14px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
}

/* Report prose inside reading sheet */
.report-sheet {
    max-width: 70ch;
    color: var(--ink-primary);
    font-size: 0.98rem;
    line-height: 1.68;
}

div[data-testid="stVerticalBlockBorderWrapper"] h1,
div[data-testid="stVerticalBlockBorderWrapper"] h2,
div[data-testid="stVerticalBlockBorderWrapper"] h3 {
    color: var(--ink-primary);
    letter-spacing: -0.015em;
    margin-top: 1.5rem;
    margin-bottom: 0.45rem;
}

div[data-testid="stVerticalBlockBorderWrapper"] h3:first-child {
    margin-top: 0.25rem;
}

div[data-testid="stVerticalBlockBorderWrapper"] p,
div[data-testid="stVerticalBlockBorderWrapper"] li {
    color: #1E293B;
    line-height: 1.68;
}

div[data-testid="stVerticalBlockBorderWrapper"] hr {
    border-color: var(--border-hairline);
    margin: 1.35rem 0;
}

/* Sources list */
.source-row {
    padding: 0.95rem 0;
    border-bottom: 1px solid var(--border-hairline);
}

.source-row:last-child {
    border-bottom: none;
}

.source-header {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 0.5rem;
    margin-bottom: 0.35rem;
}

.source-title-group {
    display: flex;
    align-items: baseline;
    gap: 0.5rem;
    flex: 1 1 320px;
}

.source-id {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--accent);
    background: var(--accent-tint);
    border: 1px solid var(--accent-border);
    padding: 0.1rem 0.45rem;
    border-radius: 6px;
}

.source-link {
    font-weight: 600;
    font-size: 0.95rem;
    color: var(--ink-primary);
    text-decoration: none;
    text-underline-offset: 3px;
}

.source-link:hover {
    color: var(--accent);
    text-decoration: underline;
}

.source-domain {
    font-size: 0.8rem;
    color: var(--ink-muted);
    font-variant-numeric: tabular-nums;
}

.source-notes {
    font-size: 0.86rem;
    color: var(--ink-secondary);
    line-height: 1.5;
    margin-top: 0.35rem;
}

.starter-label {
    font-size: 0.82rem;
    color: var(--ink-muted);
    margin: 1rem 0 0.45rem 0;
}

#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


try:
    import research_agent
except Exception as exc:
    st.markdown('<h1 class="app-title">Research Agent</h1>', unsafe_allow_html=True)
    st.error(
        f"Configuration error while loading `research_agent.py`: {exc}. "
        "Verify `GOOGLE_API_KEY` and `TAVILY_API_KEY` in `.env`, then reload."
    )
    st.stop()


STARTER_TOPICS = [
    (
        "SQLite WAL mode tradeoffs",
        "What is SQLite WAL mode and when should you use it?",
    ),
    (
        "HTTP/3 vs HTTP/2 latency",
        "How does HTTP/3 QUIC compare to HTTP/2 for web latency?",
    ),
    (
        "OpenTelemetry vs Prometheus",
        "Compare OpenTelemetry and Prometheus for microservice observability",
    ),
]


def _field(obj: object, name: str, default=None):
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def _domain_from_url(url: str) -> str:
    try:
        return urlparse(url).netloc.removeprefix("www.")
    except Exception:
        return ""


def _run_research(question: str) -> None:
    """Execute the LangGraph pipeline end-to-end and store the result in session state."""
    step_labels = {
        "plan": "Planned search queries",
        "search": "Collected web sources",
        "summarize": "Extracted source claims",
        "write": "Wrote report",
    }

    state_acc: dict = {"question": question}

    with st.status("Researching your question...", expanded=True) as status:
        st.write("Planning search queries...")
        try:
            for update in research_agent.research_graph.stream(
                {"question": question},
                stream_mode="updates",
            ):
                for node_name, payload in update.items():
                    if isinstance(payload, dict):
                        state_acc.update(payload)
                    label = step_labels.get(node_name, f"Completed {node_name}")
                    if node_name == "plan" and payload and "search_queries" in payload:
                        queries = payload["search_queries"]
                        label = f"Planned {len(queries)} search queries"
                    elif node_name == "search" and payload and "raw_sources" in payload:
                        count = len(payload["raw_sources"])
                        label = f"Collected {count} unique sources"
                    elif node_name == "summarize" and payload and "source_summaries" in payload:
                        count = len(payload["source_summaries"])
                        label = f"Summarized {count} sources"
                    st.write(label)
            status.update(label="Research ready", state="complete", expanded=False)
        except Exception as exc:
            status.update(label="Research failed", state="error", expanded=True)
            st.error(
                f"Could not complete research: {exc}. "
                "Check your API keys or network connection and try again."
            )
            return

    st.session_state["current_result"] = state_acc
    st.rerun()


def _render_prompt_bar(compact: bool = False) -> None:
    if not compact:
        st.markdown('<h1 class="app-title">Research Agent</h1>', unsafe_allow_html=True)
        st.markdown(
            '<p class="app-subtitle">'
            "Ask a question to synthesize an evidence-backed report from live web sources."
            "</p>",
            unsafe_allow_html=True,
        )

    with st.form("research_prompt_form", clear_on_submit=False, border=False):
        col_input, col_btn = st.columns([3.4, 1.35], vertical_alignment="center")
        with col_input:
            question_input = st.text_input(
                "Research question",
                placeholder="Ask a research question...",
                label_visibility="collapsed",
            )
        with col_btn:
            submitted = st.form_submit_button(
                "Research",
                icon=":material/search:",
                type="primary",
                width="stretch",
            )

    if submitted:
        cleaned = question_input.strip()
        if not cleaned:
            st.warning("Enter a research question to begin.")
        else:
            _run_research(cleaned)

    if not compact:
        st.markdown('<p class="starter-label">Try an example</p>', unsafe_allow_html=True)
        with st.container(horizontal=True, wrap=True, gap="small"):
            for idx, (label, topic) in enumerate(STARTER_TOPICS):
                if st.button(
                    label,
                    key=f"starter_{idx}",
                    width="content",
                    wrap=True,
                ):
                    _run_research(topic)


def _render_sources_tab(summaries: list) -> None:
    if not summaries:
        st.info("No external sources were retrieved for this session.")
        return

    for idx, summary in enumerate(summaries, start=1):
        title = html.escape(_field(summary, "title", "") or "Untitled source")
        url = _field(summary, "url", "")
        domain = html.escape(_domain_from_url(url))
        meta_text = domain

        safe_url = html.escape(url, quote=True)
        claims = _field(summary, "key_claims", []) or []
        useful_for = html.escape(_field(summary, "useful_for", "") or "")
        reliability = html.escape(_field(summary, "reliability_notes", "") or "")

        claims_html = "".join(f"<li>{html.escape(str(c))}</li>" for c in claims)
        st.markdown(
            f"""
            <div class="source-row">
              <div class="source-header">
                <div class="source-title-group">
                  <span class="source-id">S{idx}</span>
                  <a class="source-link" href="{safe_url}" target="_blank" rel="noopener noreferrer">{title}</a>
                </div>
                <span class="source-domain">{meta_text}</span>
              </div>
              {"<ul>" + claims_html + "</ul>" if claims_html else ""}
              <div class="source-notes">
                {f"<strong>Usefulness:</strong> {useful_for}<br/>" if useful_for else ""}
                {f"<strong>Reliability:</strong> {reliability}" if reliability else ""}
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _render_report_view(values: dict) -> None:
    question = values.get("question", "Research Report")
    summaries = values.get("source_summaries") or []
    report_body = values.get("final_report", "")

    # Compact top bar for starting another search quickly
    _render_prompt_bar(compact=True)

    st.markdown(f'<h2 class="doc-title">{html.escape(question)}</h2>', unsafe_allow_html=True)

    pill_html = '<span class="status-pill status-pill--final">Complete</span>'
    source_count_text = f"{len(summaries)} source{'s' if len(summaries) != 1 else ''}"
    st.markdown(
        f'<div class="meta-row">{pill_html}<span>{source_count_text}</span></div>',
        unsafe_allow_html=True,
    )

    # Action bar when report exists
    if report_body:
        with st.container(horizontal=True, wrap=True, gap="small"):
            st.download_button(
                "Download .md",
                data=f"# {question}\n\n{report_body}\n",
                file_name="research_report.md",
                mime="text/markdown",
                icon=":material/download:",
                width="content",
            )
            if st.button(
                "New search",
                icon=":material/refresh:",
                width="content",
            ):
                st.session_state.pop("current_result", None)
                st.rerun()

    tab_report, tab_sources = st.tabs(["Report", f"Sources ({len(summaries)})"])

    with tab_report:
        with st.container(border=True):
            if report_body:
                st.markdown(report_body)
            else:
                st.info("No report text has been generated yet.")

    with tab_sources:
        with st.container(border=True):
            _render_sources_tab(summaries)

def main() -> None:
    current_result = st.session_state.get("current_result")
    if current_result:
        _render_report_view(current_result)
    else:
        _render_prompt_bar(compact=False)


if __name__ == "__main__":
    main()
