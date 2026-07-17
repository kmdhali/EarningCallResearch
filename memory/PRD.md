# Earnings Call Insights — POC

## Original problem statement
Build a Streamlit POC that summarizes a quarterly earnings call transcript into an
investor-ready briefing exported as a professionally formatted, 2-page PDF.

## User choices (confirmed)
- LLM: Claude Sonnet 4.5 (`claude-sonnet-4-5-20250929`) via Emergent Universal Key
- Input: `.txt` only (paste OR upload)
- No cache / history
- App name: **Earnings Call Insights**

## Stack (POC)
- **Streamlit** (single-file app on port 3000; replaces React frontend via supervisor)
- **emergentintegrations** → Claude Sonnet 4.5
- **ReportLab** for the 2-page PDF
- **python-dotenv** for `EMERGENT_LLM_KEY`

## Layout
```
/app/streamlit_app/
├── app.py           # Streamlit UI + orchestration
├── analyzer.py      # LLM call → structured JSON
├── prompts.py       # System msg + 8-section JSON schema prompt
└── pdf_builder.py   # 2-page A4 ReportLab template
```
Supervisor config: `/etc/supervisor/conf.d/streamlit.conf`

## Report schema (8 sections)
executive_summary · key_highlights · financial_performance (revenue/profit/margins/growth/guidance)
· business_expansion · risks_and_concerns · management_sentiment (Positive/Neutral/Negative + rationale)
· must_not_miss · key_takeaways

## What's implemented (2026-07-17)
- Editorial UI (Fraunces serif + navy palette, no AI-slop gradients)
- Paste OR upload `.txt` transcript
- Company / Ticker / Quarter metadata in sidebar
- One-click analyze → structured JSON via Claude Sonnet 4.5
- On-screen render with metric grid + sentiment pill
- Download 2-page A4 PDF (verified: exactly 2 pages)

## Backlog / Next
- P1: Support `.pdf` and `.docx` uploads (pypdf + python-docx)
- P1: Multi-quarter QoQ comparison
- P2: Persistent history (SQLite or Mongo)
- P2: Auto-fetch transcripts by ticker + quarter
- P2: Streamlit auth / share links
