"""Builds a multi-page beginner tutorial PDF for the Earnings Call Insights app."""
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageBreak,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)

NAVY = colors.HexColor("#0B2545")
GRAPHITE = colors.HexColor("#2B2D42")
MUTED = colors.HexColor("#5C6B7A")
HAIR = colors.HexColor("#D6DBE0")
CANVAS = colors.HexColor("#FAFAF7")
CODEBG = colors.HexColor("#F1EFE8")
ACCENT = colors.HexColor("#0F766E")


def _styles():
    s = getSampleStyleSheet()
    return {
        "cover_title": ParagraphStyle(
            "ct", parent=s["Title"], fontName="Times-Bold",
            fontSize=34, leading=38, textColor=NAVY, alignment=TA_LEFT, spaceAfter=6,
        ),
        "cover_sub": ParagraphStyle(
            "cs", parent=s["Normal"], fontName="Helvetica",
            fontSize=13, leading=18, textColor=MUTED, alignment=TA_LEFT, spaceAfter=4,
        ),
        "eyebrow": ParagraphStyle(
            "eb", parent=s["Normal"], fontName="Helvetica-Bold",
            fontSize=9, leading=11, textColor=ACCENT, alignment=TA_LEFT, spaceAfter=6,
        ),
        "h1": ParagraphStyle(
            "h1", parent=s["Heading1"], fontName="Times-Bold",
            fontSize=20, leading=24, textColor=NAVY, spaceBefore=10, spaceAfter=8,
        ),
        "h2": ParagraphStyle(
            "h2", parent=s["Heading2"], fontName="Times-Bold",
            fontSize=14, leading=18, textColor=NAVY, spaceBefore=10, spaceAfter=4,
        ),
        "h3": ParagraphStyle(
            "h3", parent=s["Heading3"], fontName="Times-Bold",
            fontSize=11.5, leading=14, textColor=NAVY, spaceBefore=8, spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "body", parent=s["Normal"], fontName="Helvetica",
            fontSize=10, leading=14, textColor=GRAPHITE, alignment=TA_LEFT, spaceAfter=4,
        ),
        "bullet": ParagraphStyle(
            "bullet", parent=s["Normal"], fontName="Helvetica",
            fontSize=10, leading=14, textColor=GRAPHITE,
            leftIndent=14, bulletIndent=2, spaceAfter=2,
        ),
        "code": ParagraphStyle(
            "code", parent=s["Code"], fontName="Courier",
            fontSize=8.5, leading=11, textColor=GRAPHITE,
            leftIndent=8, rightIndent=8, spaceBefore=4, spaceAfter=6,
            backColor=CODEBG, borderPadding=6,
        ),
        "callout": ParagraphStyle(
            "callout", parent=s["Normal"], fontName="Helvetica-Oblique",
            fontSize=9.5, leading=13, textColor=NAVY, leftIndent=8, rightIndent=8,
            spaceBefore=4, spaceAfter=6, backColor=CANVAS, borderPadding=8,
        ),
        "footer": ParagraphStyle(
            "footer", parent=s["Normal"], fontName="Helvetica-Oblique",
            fontSize=8, leading=10, textColor=MUTED, alignment=TA_LEFT,
        ),
    }


def _p(text, style):
    return Paragraph(text, style)


def _bullets(items, style):
    return [Paragraph(f"•&nbsp;&nbsp;{t}", style) for t in items]


def _code(text, style):
    return Preformatted(text, style)


def _table(rows, st, col_widths=None):
    data = []
    for row in rows:
        data.append([Paragraph(c, st["body"]) for c in row])
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("GRID", (0, 0), (-1, -1), 0.3, HAIR),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, CANVAS]),
    ]))
    # For header cells that were created as Paragraphs with body style, override color to white
    for i, cell in enumerate(data[0]):
        cell.style = ParagraphStyle(
            f"hdr{i}", parent=st["body"], textColor=colors.white,
            fontName="Helvetica-Bold", fontSize=9.5,
        )
    return tbl


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(15 * mm, 10 * mm, "Earnings Call Insights — Beginner Tutorial")
    canvas.drawRightString(A4[0] - 15 * mm, 10 * mm, f"Page {doc.page}")
    canvas.setStrokeColor(HAIR)
    canvas.setLineWidth(0.3)
    canvas.line(15 * mm, 13 * mm, A4[0] - 15 * mm, 13 * mm)
    canvas.restoreState()


def build_tutorial_pdf() -> bytes:
    buf = BytesIO()
    st = _styles()

    doc = BaseDocTemplate(
        buf, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=16 * mm, bottomMargin=18 * mm,
        title="Earnings Call Insights — Beginner Tutorial",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="F")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=_footer)])

    story = []

    # ─────────── Cover ───────────
    story += [
        Spacer(1, 40 * mm),
        _p("BEGINNER TUTORIAL", st["eyebrow"]),
        _p("Earnings Call Insights", st["cover_title"]),
        _p("A friendly, line-by-line walkthrough of the whole codebase — "
           "written for students new to Python and web apps.", st["cover_sub"]),
        Spacer(1, 8),
        _p("Streamlit · Claude Sonnet 4.5 · ReportLab", st["cover_sub"]),
        Spacer(1, 80 * mm),
        _p("Contents", st["h2"]),
    ]
    toc = [
        "1. The Big Picture",
        "2. How the 4 Files Talk to Each Other",
        "3. prompts.py — The Instructions We Give the AI",
        "4. analyzer.py — Talking to Claude AI",
        "5. pdf_builder.py — Making the PDF",
        "6. app.py — The User Interface",
        "7. How Data Flows End-to-End",
        "8. Key Python Concepts Used",
        "9. What to Try Next",
    ]
    story += _bullets(toc, st["bullet"])
    story.append(PageBreak())

    # ─────────── 1. Big Picture ───────────
    story += [
        _p("1. The Big Picture", st["h1"]),
        _p("Our app does just three things:", st["body"]),
        _code(
            "   USER                    OUR APP                    OUTPUT\n"
            "   ────                    ───────                    ──────\n"
            "   Pastes a       ──►      Sends to      ──►      Report on screen\n"
            "   transcript              Claude AI                + downloadable PDF",
            st["code"],
        ),
        _p("Simple in concept — but there is interesting stuff happening under the hood. "
           "This tutorial explains every file, every function, and every important line.", st["body"]),
    ]

    # ─────────── 2. How files talk ───────────
    story += [
        _p("2. How the 4 Files Talk to Each Other", st["h1"]),
        _p("Think of the files as workers on an assembly line:", st["body"]),
        _code(
            "   app.py   ─►   prompts.py   ─►   analyzer.py   ─►   pdf_builder.py\n"
            "  (UI/Face)   (Instructions)      (AI Call)         (PDF Maker)\n"
            "     ▲                              │                      │\n"
            "     └─────── Report on screen ─────┴────── PDF download ──┘",
            st["code"],
        ),
        _table(
            [
                ["File", "Role"],
                ["app.py", "The 'face' of the app: buttons, text boxes, layout"],
                ["prompts.py", "A text file with instructions for the AI"],
                ["analyzer.py", "The translator that talks to Claude"],
                ["pdf_builder.py", "The printer that turns the report into a PDF"],
            ],
            st, col_widths=[35 * mm, 130 * mm],
        ),
        PageBreak(),
    ]

    # ─────────── 3. prompts.py ───────────
    story += [
        _p("3. prompts.py — The Instructions We Give the AI", st["h1"]),
        _p("Job: store the instructions we give to Claude. Nothing else.", st["body"]),
        _p("Think of Claude AI as a very smart intern. Vague instructions → vague results. "
           "Exact instructions → exact results.", st["body"]),

        _p("3.1 SYSTEM_MESSAGE — setting Claude's personality", st["h2"]),
        _code(
            'SYSTEM_MESSAGE = """You are an elite equity research analyst\n'
            'with 20+ years of experience covering earnings calls..."""',
            st["code"],
        ),
        _p("This is the 'role' we give Claude before asking anything. Like telling it: "
           "<i>pretend you are a top Wall Street analyst</i>. Same question → different "
           "answers based on the role. This turns generic answers into investor-grade insights.",
           st["body"]),

        _p("3.2 ANALYSIS_PROMPT_TEMPLATE — the actual task", st["h2"]),
        _code(
            'ANALYSIS_PROMPT_TEMPLATE = """Analyze the following transcript...\n'
            '\n'
            'Return ONLY a JSON object with EXACTLY this schema:\n'
            '{\n'
            '  "executive_summary": "...",\n'
            '  "key_highlights": [...],\n'
            '  ...\n'
            '}\n'
            '\n'
            'TRANSCRIPT: """{transcript}"""\n'
            '"""',
            st["code"],
        ),
        _p("A template is a piece of text with placeholders like <b>{transcript}</b>, "
           "<b>{company}</b>. Later, <font face='Courier'>analyzer.py</font> fills these in "
           "with real values.", st["body"]),

        _p("Why JSON instead of prose?", st["h3"]),
        _p("Because our code needs to <b>read</b> Claude's reply and place pieces into the PDF. "
           "Free-form text is hard for code; JSON is like a labeled box — code can easily "
           "pick out what it needs.", st["body"]),

        _p("Golden Rule of Prompt Engineering", st["h3"]),
        _p("The clearer your instructions, the better the AI's output. That's why we use "
           "strict language: 'Return ONLY a JSON object', 'No prose outside the JSON', "
           "'No markdown fences'.", st["callout"]),
        PageBreak(),
    ]

    # ─────────── 4. analyzer.py ───────────
    story += [
        _p("4. analyzer.py — Talking to Claude AI", st["h1"]),
        _p("Job: take the transcript, send it to Claude, get back a structured report.", st["body"]),

        _p("4.1 The imports", st["h2"]),
        _code(
            "import asyncio\n"
            "import json\n"
            "import os\n"
            "import re\n"
            "import uuid\n"
            "from dotenv import load_dotenv\n"
            "from emergentintegrations.llm.chat import LlmChat, UserMessage\n"
            "from prompts import ANALYSIS_PROMPT_TEMPLATE, SYSTEM_MESSAGE",
            st["code"],
        ),
        _table(
            [
                ["Import", "Purpose"],
                ["asyncio", "Lets us call async functions (Claude's SDK is async)"],
                ["json", "Turns text into structured Python data"],
                ["os", "Reads environment variables (our API key)"],
                ["re", "Regular expressions — pattern matching in text"],
                ["uuid", "Generates unique IDs for each chat session"],
                ["dotenv", "Loads secrets from the .env file"],
                ["emergentintegrations", "Library that talks to Claude/GPT/Gemini"],
            ],
            st, col_widths=[45 * mm, 120 * mm],
        ),

        _p("4.2 Loading the secret key", st["h2"]),
        _code(
            'load_dotenv("/app/backend/.env")\n'
            'EMERGENT_LLM_KEY = os.environ.get("EMERGENT_LLM_KEY")\n'
            'MODEL_PROVIDER = "anthropic"\n'
            'MODEL_NAME = "claude-sonnet-4-5-20250929"',
            st["code"],
        ),
        _p("<b>load_dotenv(...)</b> reads the .env file and loads variables into memory. "
           "<b>os.environ.get(...)</b> grabs the key. Never hardcode secrets in code — if you "
           "push to GitHub with keys in it, hackers can steal them and rack up bills.",
           st["body"]),

        _p("4.3 Cleaning up the AI's response", st["h2"]),
        _code(
            "def _strip_code_fences(text: str) -> str:\n"
            "    text = text.strip()\n"
            "    fence = re.match(r'^```(?:json)?\\s*(.*?)\\s*```$', text, re.DOTALL)\n"
            "    if fence:\n"
            "        return fence.group(1).strip()\n"
            "    return text",
            st["code"],
        ),
        _p("Sometimes Claude wraps JSON in markdown code blocks. This function removes that "
           "wrapping so <b>json.loads()</b> works. The underscore prefix means 'helper — "
           "don't use from outside this file'.", st["body"]),

        _p("4.4 Extracting the JSON", st["h2"]),
        _code(
            "def _extract_json(text: str) -> Dict[str, Any]:\n"
            "    cleaned = _strip_code_fences(text)\n"
            "    try:\n"
            "        return json.loads(cleaned)\n"
            "    except json.JSONDecodeError:\n"
            "        pass\n"
            "    start = cleaned.find('{')\n"
            "    end = cleaned.rfind('}')\n"
            "    if start != -1 and end != -1 and end > start:\n"
            "        return json.loads(cleaned[start:end + 1])\n"
            "    raise ValueError('Model did not return valid JSON.')",
            st["code"],
        ),
        _p("Turns Claude's text into a Python dictionary. First try the direct parse. If that "
           "fails, fall back: find the first '{' and last '}' and try again. This is called "
           "<b>defensive programming</b> — expecting things to sometimes go wrong.", st["body"]),
        PageBreak(),

        _p("4.5 The actual AI call", st["h2"]),
        _code(
            "async def _run_analysis(prompt: str) -> str:\n"
            "    chat = LlmChat(\n"
            "        api_key=EMERGENT_LLM_KEY,\n"
            "        session_id=f'earnings-{uuid.uuid4()}',\n"
            "        system_message=SYSTEM_MESSAGE,\n"
            "    ).with_model(MODEL_PROVIDER, MODEL_NAME)\n"
            "    response = await chat.send_message(UserMessage(text=prompt))\n"
            "    return response",
            st["code"],
        ),
        _p("This is the heart of the app. Steps:", st["body"]),
        *_bullets([
            "<b>async def</b> — asynchronous function (can wait without freezing the app)",
            "<b>LlmChat(...)</b> — create a new chat session with Claude",
            "<b>.with_model(...)</b> — pick which model (Claude Sonnet 4.5)",
            "<b>await chat.send_message(...)</b> — send prompt and wait for reply",
        ], st["bullet"]),
        _p("What does <b>await</b> mean? Talking to Claude takes 5-20 seconds. <b>await</b> tells "
           "Python: 'go do other stuff while you wait, come back when the answer is ready'. "
           "Without it, the whole app would freeze.", st["callout"]),

        _p("4.6 The public function (the front door)", st["h2"]),
        _code(
            "def analyze_transcript(transcript, company='Not provided',\n"
            "                        ticker='Not provided', quarter='Not provided'):\n"
            "    prompt = ANALYSIS_PROMPT_TEMPLATE.format(\n"
            "        company=company, ticker=ticker, quarter=quarter,\n"
            "        transcript=transcript.strip(),\n"
            "    )\n"
            "    raw = asyncio.run(_run_analysis(prompt))\n"
            "    return _extract_json(raw)",
            st["code"],
        ),
        _p("This is what <font face='Courier'>app.py</font> actually calls. It fills the template "
           "with real values, runs the async AI call (using <b>asyncio.run</b> to bridge async→sync "
           "so Streamlit can use it), and returns a parsed dictionary.", st["body"]),
        PageBreak(),
    ]

    # ─────────── 5. pdf_builder.py ───────────
    story += [
        _p("5. pdf_builder.py — Making the PDF", st["h1"]),
        _p("Job: turn the dictionary from <font face='Courier'>analyzer.py</font> into a "
           "beautiful 2-page PDF using <b>ReportLab</b> — think of it as 'Microsoft Word for Python'.",
           st["body"]),

        _p("5.1 The color palette", st["h2"]),
        _code(
            'NAVY = colors.HexColor("#0B2545")\n'
            'GRAPHITE = colors.HexColor("#2B2D42")\n'
            'EMERALD = colors.HexColor("#0F766E")\n'
            'AMBER   = colors.HexColor("#B45309")\n'
            'CRIMSON = colors.HexColor("#B91C1C")',
            st["code"],
        ),
        _p("Named colors instead of repeating hex codes. Design tip: these are the colors of a "
           "Bloomberg / Financial Times research note — professional and understated.", st["body"]),

        _p("5.2 Sentiment color picker", st["h2"]),
        _code(
            "def _sentiment_color(label):\n"
            "    l = (label or '').strip().lower()\n"
            "    if l == 'positive':  return EMERALD\n"
            "    if l == 'negative':  return CRIMSON\n"
            "    return AMBER",
            st["code"],
        ),

        _p("5.3 Text styles", st["h2"]),
        _p("A <b>style</b> is a preset for how text should look — font, size, color, spacing. "
           "Just like MS Word has 'Heading 1' and 'Normal', we define our own: <b>title</b>, "
           "<b>h2</b>, <b>body</b>, <b>bullet</b>, <b>metric_val</b>.", st["body"]),

        _p("5.4 Building bullets (list comprehension)", st["h2"]),
        _code(
            "def _bullets(items, style):\n"
            "    return [Paragraph(f'•  {item}', style) for item in items if item]",
            st["code"],
        ),
        _p("This is a <b>list comprehension</b> — a compact way to build a list. Translation: "
           "'for every item, make a Paragraph with a bullet in front, skip empty items'.",
           st["body"]),

        _p("5.5 Assembling the PDF", st["h2"]),
        _code(
            "def build_pdf(report, meta) -> bytes:\n"
            "    buf = BytesIO()\n"
            "    doc = BaseDocTemplate(buf, pagesize=A4, ...)\n"
            "    ...\n"
            "    doc.build([page1, PageBreak(), page2_wrapped])\n"
            "    return buf.getvalue()",
            st["code"],
        ),
        *_bullets([
            "Create an in-memory file (BytesIO) — no need to touch disk",
            "Set A4 paper size and margins",
            "Build a list of 'flowables' (paragraphs, tables, spacers)",
            "Force a PageBreak() between page 1 and page 2 — always exactly 2 pages",
            "doc.build(...) renders everything into PDF bytes",
        ], st["bullet"]),

        _p("The KeepInFrame trick", st["h3"]),
        _p("What if the AI generates too much text and it overflows to page 3? "
           "<b>KeepInFrame(..., mode='shrink')</b> automatically shrinks the text if it doesn't "
           "fit. Result: <b>guaranteed 2 pages, always</b>.", st["callout"]),
        PageBreak(),
    ]

    # ─────────── 6. app.py ───────────
    story += [
        _p("6. app.py — The User Interface", st["h1"]),
        _p("Job: show the UI, handle button clicks, tie everything together. "
           "This is the biggest file, but it's mostly UI setup.", st["body"]),

        _p("6.1 Page configuration", st["h2"]),
        _code(
            'st.set_page_config(\n'
            '    page_title="Earnings Call Insights",\n'
            '    page_icon="◆",\n'
            '    layout="wide",\n'
            '    initial_sidebar_state="expanded",\n'
            ')',
            st["code"],
        ),
        _p("<b>Streamlit</b> is a Python library that makes web UIs super simple. This sets the "
           "browser tab title, favicon, and layout. <b>layout='wide'</b> uses the full width for "
           "a professional look.", st["body"]),

        _p("6.2 Custom CSS styling", st["h2"]),
        _p("Streamlit's default styling looks generic. We inject our own CSS with <b>st.markdown"
           "(CSS, unsafe_allow_html=True)</b> to get the Bloomberg-terminal aesthetic: Fraunces "
           "serif headings + Inter body font + dark navy sidebar + colored sentiment pills.",
           st["body"]),

        _p("6.3 The sidebar", st["h2"]),
        _code(
            'with st.sidebar:\n'
            '    st.markdown("### Call Details")\n'
            '    company = st.text_input("Company")\n'
            '    ticker  = st.text_input("Ticker")\n'
            '    quarter = st.text_input("Quarter")',
            st["code"],
        ),
        _p("<b>with st.sidebar:</b> — everything inside goes into the left sidebar. "
           "<b>st.text_input(...)</b> creates a text box and returns whatever the user types.",
           st["body"]),

        _p("6.4 Tabs for paste vs upload", st["h2"]),
        _code(
            'tab_paste, tab_upload = st.tabs(["Paste text", "Upload .txt"])\n'
            '\n'
            'with tab_paste:\n'
            '    pasted = st.text_area("Paste transcript", height=260)\n'
            '\n'
            'with tab_upload:\n'
            '    uploaded = st.file_uploader("Upload a .txt file", type=["txt"])\n'
            '    if uploaded is not None:\n'
            '        text = uploaded.read().decode("utf-8", errors="ignore")',
            st["code"],
        ),
        _p("Two ways to input the transcript. <b>.read().decode(...)</b> converts raw bytes from "
           "the uploaded file into readable text.", st["body"]),

        _p("6.5 The Analyze button", st["h2"]),
        _code(
            'analyze_clicked = st.button(\n'
            '    "Analyze Transcript",\n'
            '    type="primary",\n'
            '    disabled=(word_count < 50),\n'
            ')',
            st["code"],
        ),
        _p("The button is <b>disabled</b> when the transcript is too short (&lt; 50 words). "
           "<b>st.button(...)</b> returns <b>True</b> when clicked, <b>False</b> otherwise.",
           st["body"]),
        PageBreak(),

        _p("6.6 The big moment — running analysis", st["h2"]),
        _code(
            "if analyze_clicked:\n"
            "    with st.spinner('Reading transcript...'):\n"
            "        try:\n"
            "            report = analyze_transcript(transcript, company, ticker, quarter)\n"
            "            st.session_state['report'] = report\n"
            "        except Exception as exc:\n"
            "            st.error(f'Analysis failed: {exc}')",
            st["code"],
        ),
        _p("When the user clicks Analyze: show a spinner, call our analyzer, and save the "
           "result in <b>st.session_state</b> so it survives across reruns.", st["body"]),

        _p("What is st.session_state?", st["h3"]),
        _p("Streamlit re-runs the whole script every time the user clicks anything. Normally "
           "variables would reset. <b>st.session_state</b> is a special dictionary that "
           "<b>persists between clicks</b>. That's how we keep the report visible after clicking "
           "'Analyze'.", st["callout"]),

        _p("6.7 The download button", st["h2"]),
        _code(
            "st.download_button(\n"
            "    label='Download 2-Page PDF Report',\n"
            "    data=st.session_state['pdf_bytes'],\n"
            "    file_name=f'{fname}.pdf',\n"
            "    mime='application/pdf',\n"
            ")",
            st["code"],
        ),
        _p("<b>st.download_button</b> is a Streamlit built-in that handles the entire download "
           "flow automatically — no server routes, no headers to configure.", st["body"]),
        PageBreak(),
    ]

    # ─────────── 7. Data flow ───────────
    story += [
        _p("7. How Data Flows End-to-End", st["h1"]),
        _p("Let's follow one click all the way through:", st["body"]),
        _code(
            "1.  USER pastes transcript, clicks 'Analyze Transcript'\n"
            "                       │\n"
            "                       ▼\n"
            "2.  app.py catches the click, calls analyze_transcript(...)\n"
            "                       │\n"
            "                       ▼\n"
            "3.  analyzer.py fills the prompt template from prompts.py\n"
            "                       │\n"
            "                       ▼\n"
            "4.  analyzer.py calls Claude Sonnet 4.5 (5-20 sec — spinner shows)\n"
            "                       │\n"
            "                       ▼\n"
            "5.  Claude returns a JSON string\n"
            "                       │\n"
            "                       ▼\n"
            "6.  analyzer.py parses JSON into a Python dictionary\n"
            "                       │\n"
            "                       ▼\n"
            "7.  app.py stores the dictionary in st.session_state\n"
            "                       │\n"
            "                       ▼\n"
            "8.  app.py renders the report on screen\n"
            "                       │\n"
            "                       ▼\n"
            "9.  app.py calls pdf_builder.build_pdf(...) → PDF bytes\n"
            "                       │\n"
            "                       ▼\n"
            "10. Download button appears → user clicks → PDF downloads!",
            st["code"],
        ),
    ]

    # ─────────── 8. Concepts ───────────
    story += [
        _p("8. Key Python Concepts Used", st["h1"]),
        _p("A quick glossary of concepts to Google & learn more deeply:", st["body"]),
        _table(
            [
                ["Concept", "Where it appears", "What to learn"],
                ["Dictionary", "Everywhere — Claude's JSON is a dict", ".get(), .keys(), key/value pairs"],
                ["List comprehension", "[Paragraph(...) for item in items]", "Compact loops"],
                ["f-strings", "f'earnings-{uuid.uuid4()}'", "String formatting"],
                ["Type hints", "str, Dict[str, Any]", "Optional, improve clarity"],
                ["async / await", "analyzer._run_analysis", "Non-blocking function calls"],
                ["Environment vars", "os.environ.get(...)", "Secrets management"],
                ["try / except", "AI call error handling", "Graceful failure"],
                ["st.session_state", "Persisting the report", "Streamlit reactivity"],
            ],
            st, col_widths=[38 * mm, 65 * mm, 62 * mm],
        ),
        PageBreak(),
    ]

    # ─────────── 9. What to try ───────────
    story += [
        _p("9. What to Try Next (Hands-on Practice)", st["h1"]),
        _p("Now that you understand the code, try these small challenges to build confidence:",
           st["body"]),
        *_bullets([
            "<b>Change the app name</b> → Edit <font face='Courier'>app.py</font> line ~85 (brand-title div)",
            "<b>Change the color theme</b> → Edit the color constants in <font face='Courier'>pdf_builder.py</font>",
            "<b>Add a new section</b> to the report (e.g., 'Competitor Mentions'): add it to the "
            "JSON schema in prompts.py, render it in app.py, and add it in pdf_builder.py",
            "<b>Change the model</b> to GPT-5 → In analyzer.py set MODEL_PROVIDER='openai' and "
            "MODEL_NAME='gpt-5.4'",
            "<b>Add a word-count limit</b> for the transcript (e.g., max 20,000 words)",
        ], st["bullet"]),

        _p("Recommended Learning Resources", st["h2"]),
        *_bullets([
            "<b>Python basics</b>: docs.python.org/3/tutorial/",
            "<b>Streamlit</b>: docs.streamlit.io (quick start is excellent)",
            "<b>ReportLab</b>: reportlab.com/docs/reportlab-userguide.pdf",
            "<b>JSON & APIs</b>: search 'REST APIs for beginners'",
            "<b>Prompt engineering</b>: docs.anthropic.com/claude/docs/introduction-to-prompt-design",
        ], st["bullet"]),

        Spacer(1, 20),
        _p("That's the whole app end-to-end. Happy building!", st["callout"]),
        Spacer(1, 30),
        _p("Generated by Earnings Call Insights · Beginner Tutorial · v1", st["footer"]),
    ]

    doc.build(story)
    pdf_bytes = buf.getvalue()
    buf.close()
    return pdf_bytes


if __name__ == "__main__":
    data = build_tutorial_pdf()
    out = "/app/streamlit_app/tutorial.pdf"
    with open(out, "wb") as f:
        f.write(data)
    print(f"Wrote {len(data)} bytes to {out}")
