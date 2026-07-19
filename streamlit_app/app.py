"""Earnings Call Insights - Streamlit POC.

A single-page Streamlit app that summarizes a quarterly earnings call transcript
into a concise, 2-page investor-ready PDF using Claude Sonnet 4.5.
"""
import re
from datetime import datetime

import streamlit as st

from analyzer import analyze_transcript
from pdf_builder import build_pdf

# ------------------------------------------------------------------
# Page config + editorial styling
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Earnings Call Insights",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600;9..144,700&family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', system-ui, sans-serif;
    color: #2B2D42;
}
h1, h2, h3, .brand-title {
    font-family: 'Fraunces', Georgia, serif !important;
    color: #0B2545 !important;
    letter-spacing: -0.01em;
}
.brand-wrap {
    border-bottom: 1px solid #D6DBE0;
    padding-bottom: 14px;
    margin-bottom: 22px;
}
.brand-eyebrow {
    text-transform: uppercase;
    letter-spacing: 0.22em;
    color: #5C6B7A;
    font-size: 11px;
    font-weight: 600;
}
.brand-title {
    font-size: 44px;
    line-height: 1.05;
    font-weight: 700;
    margin: 4px 0 6px 0;
}
.brand-sub {
    color: #5C6B7A;
    font-size: 14px;
    max-width: 640px;
}
.section-label {
    text-transform: uppercase;
    letter-spacing: 0.18em;
    color: #0B2545;
    font-size: 11px;
    font-weight: 700;
    margin-top: 22px;
    margin-bottom: 10px;
}
.pill {
    display: inline-block;
    padding: 6px 14px;
    border-radius: 999px;
    font-weight: 700;
    font-size: 12px;
    letter-spacing: 0.06em;
    color: white;
}
.pill-positive { background: #0F766E; }
.pill-neutral  { background: #B45309; }
.pill-negative { background: #B91C1C; }
.metric-card {
    background: #FAFAF7;
    border: 1px solid #D6DBE0;
    padding: 14px 16px;
    border-radius: 6px;
    height: 100%;
}
.metric-label {
    text-transform: uppercase;
    letter-spacing: 0.14em;
    color: #5C6B7A;
    font-size: 10px;
    font-weight: 600;
}
.metric-value {
    font-family: 'Fraunces', Georgia, serif;
    color: #0B2545;
    font-size: 17px;
    font-weight: 600;
    margin-top: 6px;
    line-height: 1.25;
}
.report-bullet {
    padding: 4px 0;
    color: #2B2D42;
    line-height: 1.55;
}
.report-bullet::before {
    content: "▸ ";
    color: #0B2545;
    font-weight: bold;
}
.executive-block {
    background: #FAFAF7;
    border-left: 3px solid #0B2545;
    padding: 14px 18px;
    font-size: 15px;
    line-height: 1.6;
    color: #2B2D42;
}
.rationale {
    color: #5C6B7A;
    font-size: 13.5px;
    margin-top: 8px;
    max-width: 720px;
}
div[data-testid="stSidebar"] {
    background: #0B2545;
}
div[data-testid="stSidebar"] * { color: #EDEFF3 !important; }
div[data-testid="stSidebar"] input, div[data-testid="stSidebar"] textarea {
    background: #163A66 !important;
    color: #FFFFFF !important;
    border: 1px solid #2A4E7A !important;
}
.stButton>button {
    background: #0B2545;
    color: white;
    border: none;
    padding: 10px 26px;
    border-radius: 4px;
    font-weight: 600;
    letter-spacing: 0.04em;
}
.stButton>button:hover {
    background: #163A66;
    color: white;
}
.stDownloadButton>button {
    background: #0F766E;
    color: white;
    border: none;
    padding: 10px 26px;
    border-radius: 4px;
    font-weight: 600;
    letter-spacing: 0.04em;
}
.stDownloadButton>button:hover { background: #115E59; color: white; }
footer, header[data-testid="stHeader"] {visibility: hidden;}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ------------------------------------------------------------------
# Header
# ------------------------------------------------------------------
st.markdown(
    """
    <div class="brand-wrap" data-testid="app-header">
      <div class="brand-eyebrow">Research · Quarterly Earnings</div>
      <div class="brand-title">Earnings Call Insights</div>
      <div class="brand-sub">
        Paste a quarterly earnings call transcript and receive a concise, investor-ready
        briefing — analyzed by Claude Sonnet 4.5 and exported as a professionally formatted
        two-page PDF.
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ------------------------------------------------------------------
# Sidebar - metadata
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Call Details")
    st.caption("Optional — appears on the report header.")
    company = st.text_input("Company", placeholder="e.g. Reliance Industries", key="company_input")
    ticker = st.text_input("Ticker", placeholder="e.g. RELIANCE.NS", key="ticker_input")
    quarter = st.text_input("Quarter", placeholder="e.g. Q3 FY26", key="quarter_input")

    st.markdown("---")
    st.markdown("### Learn the code")
    try:
        with open("/app/streamlit_app/tutorial.pdf", "rb") as _tut:
            _tutorial_bytes = _tut.read()
        st.download_button(
            label="Download Beginner Tutorial (PDF)",
            data=_tutorial_bytes,
            file_name="earnings_call_insights_tutorial.pdf",
            mime="application/pdf",
            key="download-tutorial-btn",
            use_container_width=True,
        )
        st.caption("A friendly, line-by-line walkthrough of the whole codebase.")
    except FileNotFoundError:
        st.caption("Tutorial PDF not found.")

    st.markdown("---")
    st.markdown("### About")
    st.caption(
        "This is a proof-of-concept. The briefing is model-generated and should not be "
        "treated as investment advice."
    )


# ------------------------------------------------------------------
# Input area
# ------------------------------------------------------------------
st.markdown('<div class="section-label">Transcript Input</div>', unsafe_allow_html=True)

tab_paste, tab_upload = st.tabs(["Paste text", "Upload .txt"])

with tab_paste:
    pasted = st.text_area(
        label="Paste transcript",
        height=260,
        placeholder="Paste the full earnings call transcript here...",
        label_visibility="collapsed",
        key="pasted_transcript",
    )

with tab_upload:
    uploaded = st.file_uploader(
        "Upload a .txt transcript file",
        type=["txt"],
        label_visibility="collapsed",
        key="uploaded_transcript",
    )
    uploaded_text = ""
    if uploaded is not None:
        try:
            uploaded_text = uploaded.read().decode("utf-8", errors="ignore")
            st.success(f"Loaded {len(uploaded_text):,} characters from {uploaded.name}")
        except Exception as exc:
            st.error(f"Could not read file: {exc}")

transcript = (pasted or "").strip() or (uploaded_text or "").strip()
word_count = len(re.findall(r"\S+", transcript))

col_meta_a, col_meta_b, col_meta_c = st.columns([1, 1, 2])
col_meta_a.markdown(f"**Words:** {word_count:,}")
col_meta_b.markdown(f"**Chars:** {len(transcript):,}")

analyze_clicked = st.button(
    "Analyze Transcript",
    type="primary",
    disabled=(word_count < 50),
    key="analyze-btn",
)

if word_count and word_count < 50:
    st.info("Transcript looks short. Please paste at least 50 words for a meaningful analysis.")

# ------------------------------------------------------------------
# Run analysis
# ------------------------------------------------------------------
if analyze_clicked:
    st.session_state.pop("report", None)
    st.session_state.pop("pdf_bytes", None)
    with st.spinner("Reading transcript · extracting financials · composing report…"):
        try:
            report = analyze_transcript(
                transcript=transcript,
                company=company.strip() or "Not provided",
                ticker=ticker.strip() or "Not provided",
                quarter=quarter.strip() or "Not provided",
            )
            st.session_state["report"] = report
            st.session_state["meta"] = {
                "company": company.strip(),
                "ticker": ticker.strip(),
                "quarter": quarter.strip(),
            }
        except Exception as exc:
            st.error(f"Analysis failed: {exc}")


# ------------------------------------------------------------------
# Render report
# ------------------------------------------------------------------
def _sentiment_pill_class(label: str) -> str:
    l = (label or "").strip().lower()
    if l == "positive":
        return "pill-positive"
    if l == "negative":
        return "pill-negative"
    return "pill-neutral"


if "report" in st.session_state:
    report = st.session_state["report"]
    meta = st.session_state.get("meta", {})
    fin = report.get("financial_performance", {}) or {}
    sent = report.get("management_sentiment", {}) or {}
    sent_label = sent.get("label", "Neutral")

    st.markdown("---")

    # Report header
    header_left, header_right = st.columns([3, 1])
    with header_left:
        title_bits = " · ".join(
            [x for x in [meta.get("company"), meta.get("ticker"), meta.get("quarter")] if x]
        ) or "Earnings Briefing"
        st.markdown(
            f"<h2 style='margin-bottom:2px'>{title_bits}</h2>"
            f"<div style='color:#5C6B7A;font-size:13px'>Generated {datetime.now().strftime('%b %d, %Y · %H:%M')}</div>",
            unsafe_allow_html=True,
        )
    with header_right:
        st.markdown(
            f"<div style='text-align:right'>"
            f"<span class='pill {_sentiment_pill_class(sent_label)}'>{sent_label.upper()}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )

    # Executive summary
    st.markdown('<div class="section-label">Executive Summary</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="executive-block" data-testid="executive-summary">'
        f'{report.get("executive_summary", "Not available.")}</div>',
        unsafe_allow_html=True,
    )

    # Financial metrics
    st.markdown('<div class="section-label">Financial Performance</div>', unsafe_allow_html=True)
    metric_cols = st.columns(5)
    metric_defs = [
        ("Revenue", fin.get("revenue")),
        ("Profit", fin.get("profit")),
        ("Margins", fin.get("margins")),
        ("Growth", fin.get("growth")),
        ("Guidance", fin.get("guidance")),
    ]
    for col, (lbl, val) in zip(metric_cols, metric_defs):
        col.markdown(
            f'<div class="metric-card"><div class="metric-label">{lbl}</div>'
            f'<div class="metric-value">{val or "Not disclosed"}</div></div>',
            unsafe_allow_html=True,
        )
    if fin.get("notes"):
        st.markdown(
            f'<div class="rationale" style="margin-top:14px">{fin["notes"]}</div>',
            unsafe_allow_html=True,
        )

    # Two-column detail
    left, right = st.columns(2)

    with left:
        st.markdown('<div class="section-label">Key Highlights</div>', unsafe_allow_html=True)
        for h in report.get("key_highlights", []):
            st.markdown(f'<div class="report-bullet">{h}</div>', unsafe_allow_html=True)

        st.markdown(
            '<div class="section-label">Business Expansion & Strategy</div>',
            unsafe_allow_html=True,
        )
        for h in report.get("business_expansion", []):
            st.markdown(f'<div class="report-bullet">{h}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-label">Key Takeaways</div>', unsafe_allow_html=True)
        for h in report.get("key_takeaways", []):
            st.markdown(f'<div class="report-bullet">{h}</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="section-label">Risks & Concerns</div>', unsafe_allow_html=True)
        for h in report.get("risks_and_concerns", []):
            st.markdown(f'<div class="report-bullet">{h}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-label">Investors Should Not Miss</div>', unsafe_allow_html=True)
        for h in report.get("must_not_miss", []):
            st.markdown(f'<div class="report-bullet">{h}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-label">Management Sentiment</div>', unsafe_allow_html=True)
        st.markdown(
            f"<div class='rationale'><b>{sent_label}</b> — {sent.get('rationale','')}</div>",
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # PDF export
    if "pdf_bytes" not in st.session_state:
        try:
            st.session_state["pdf_bytes"] = build_pdf(report, meta)
        except Exception as exc:
            st.error(f"PDF generation failed: {exc}")

    if st.session_state.get("pdf_bytes"):
        fname_bits = [x for x in [meta.get("ticker") or meta.get("company"), meta.get("quarter")] if x]
        fname = ("_".join(fname_bits) or "earnings_call_insights").replace(" ", "_")
        st.download_button(
            label="Download 2-Page PDF Report",
            data=st.session_state["pdf_bytes"],
            file_name=f"{fname}.pdf",
            mime="application/pdf",
            key="download-pdf-btn",
        )
