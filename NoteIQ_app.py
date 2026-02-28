"""
╔══════════════════════════════════════════════════════════════════╗
║        NoteIQ – Smart Study Notes Generator                      ║
║        Stack: Streamlit · Groq LLM · PyPDF2                      ║
╠══════════════════════════════════════════════════════════════════╣
║  HOW TO SET YOUR GROQ API KEY:                                   ║
║  ① Linux/Mac  → export GROQ_API_KEY="gsk_xxxx"                  ║
║  ② Windows    → set GROQ_API_KEY=gsk_xxxx                       ║
║  ③ .env file  → GROQ_API_KEY=gsk_xxxx  (in project root)        ║
║  Get free key: https://console.groq.com                         ║
╚══════════════════════════════════════════════════════════════════╝
"""

import os
import io
import textwrap
import time

import streamlit as st
from groq import Groq
import PyPDF2
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="NoteIQ",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────
#  SESSION STATE DEFAULTS
# ─────────────────────────────────────────────────────────────────────
defaults = {
    "dark_mode":   True,
    "pdf_text":    "",
    "summary":     "",
    "notes":       "",
    "mcqs":        "",
    "viva":        "",
    "filename":    "",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─────────────────────────────────────────────────────────────────────
#  THEME
# ─────────────────────────────────────────────────────────────────────
if st.session_state.dark_mode:
    T = {
        "bg":          "#0d0f1c",
        "bg_card":     "#141728",
        "bg_card2":    "#1b2038",
        "bg_sidebar":  "#0f1120",
        "border":      "rgba(110,86,253,0.28)",
        "text":        "#e8eaff",
        "text_muted":  "#7a85a8",
        "accent1":     "#6e56fd",
        "accent2":     "#3b9eff",
        "accent3":     "#00d4c8",
        "accent4":     "#f75c8d",
        "glow":        "rgba(110,86,253,0.35)",
    }
else:
    T = {
        "bg":          "#f0f2ff",
        "bg_card":     "#ffffff",
        "bg_card2":    "#f5f6ff",
        "bg_sidebar":  "#eceffe",
        "border":      "rgba(110,86,253,0.22)",
        "text":        "#1a1d3a",
        "text_muted":  "#5a6080",
        "accent1":     "#6e56fd",
        "accent2":     "#3b9eff",
        "accent3":     "#00b8ad",
        "accent4":     "#e03070",
        "glow":        "rgba(110,86,253,0.18)",
    }

# ─────────────────────────────────────────────────────────────────────
#  GLOBAL CSS
# ─────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Fira+Code:wght@400;500&display=swap');

:root {{
  --bg:         {T['bg']};
  --bg-card:    {T['bg_card']};
  --bg-card2:   {T['bg_card2']};
  --bg-sidebar: {T['bg_sidebar']};
  --border:     {T['border']};
  --text:       {T['text']};
  --muted:      {T['text_muted']};
  --a1:         {T['accent1']};
  --a2:         {T['accent2']};
  --a3:         {T['accent3']};
  --a4:         {T['accent4']};
  --glow:       {T['glow']};
  --radius:     18px;
  --radius-sm:  12px;
}}

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

html, body, [class*="css"], .stApp, .main, section.main, .block-container {{
  font-family: 'Plus Jakarta Sans', sans-serif !important;
  background-color: var(--bg) !important;
  color: var(--text) !important;
}}

.stApp {{
  background:
    radial-gradient(ellipse 70% 55% at 15% 0%,   rgba(110,86,253,0.18) 0%, transparent 65%),
    radial-gradient(ellipse 55% 40% at 85% 5%,   rgba(59,158,255,0.13) 0%, transparent 60%),
    radial-gradient(ellipse 45% 55% at 5%  85%,  rgba(0,212,200,0.09)  0%, transparent 60%),
    radial-gradient(ellipse 50% 35% at 90% 90%,  rgba(247,92,141,0.08) 0%, transparent 55%),
    var(--bg) !important;
}}

.block-container {{
  max-width: 1280px !important;
  padding: 1.5rem 2rem 4rem !important;
}}

/* ── HERO ── */
.hero {{ text-align: center; padding: 2rem 1rem 2rem; position: relative; }}
.hero-logo {{
  width: 80px; height: 80px;
  background: linear-gradient(135deg, var(--a1), var(--a2));
  border-radius: 24px;
  display: inline-flex; align-items: center; justify-content: center;
  font-size: 2.2rem;
  box-shadow: 0 12px 40px var(--glow);
  margin-bottom: 1.1rem;
  animation: floatY 5s ease-in-out infinite;
  position: relative;
}}
.hero-logo::after {{
  content: ''; position: absolute; inset: -3px; border-radius: 27px;
  background: linear-gradient(135deg, var(--a1), var(--a2), var(--a3));
  z-index: -1; opacity: 0.4;
  animation: pulseRing 3s ease-in-out infinite;
}}
@keyframes floatY {{
  0%,100% {{ transform: translateY(0px) rotate(0deg); }}
  50%      {{ transform: translateY(-10px) rotate(2deg); }}
}}
@keyframes pulseRing {{
  0%,100% {{ transform: scale(1); opacity:0.4; }}
  50%      {{ transform: scale(1.1); opacity:0.1; }}
}}
.hero-title {{
  font-size: clamp(2rem, 5vw, 3.2rem); font-weight: 800;
  background: linear-gradient(100deg, var(--a1) 20%, var(--a2) 55%, var(--a3) 90%);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  background-clip: text; letter-spacing: -1px; line-height: 1.1; margin-bottom: 0.5rem;
}}
.hero-sub {{
  color: var(--muted); font-size: clamp(0.85rem, 2vw, 1rem);
  font-weight: 400; max-width: 520px; margin: 0 auto;
}}

/* ── CARDS ── */
.card {{
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 1.8rem; margin-bottom: 1.4rem;
  box-shadow: 0 4px 30px var(--glow), 0 1px 0 rgba(255,255,255,0.04) inset;
  transition: border-color 0.3s, box-shadow 0.3s, transform 0.25s;
}}
.card:hover {{
  border-color: rgba(110,86,253,0.55);
  box-shadow: 0 8px 50px var(--glow);
  transform: translateY(-2px);
}}

/* ── SETTINGS CARD ── */
.settings-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
  margin-top: 0.8rem;
}}
.setting-item {{
  background: var(--bg-card2);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 1rem 1.1rem;
}}
.setting-label {{
  font-size: 0.72rem; font-weight: 700;
  letter-spacing: 0.8px; text-transform: uppercase;
  color: var(--muted); margin-bottom: 0.5rem;
}}
.setting-full {{
  background: var(--bg-card2);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 1rem 1.1rem;
  margin-top: 1rem;
}}

/* ── TOGGLE PILLS ── */
.toggle-row {{
  display: flex; gap: 0.5rem; flex-wrap: wrap; margin-top: 0.3rem;
}}
.pill {{
  padding: 0.3rem 0.85rem; border-radius: 50px; cursor: pointer;
  font-size: 0.78rem; font-weight: 600; border: 1.5px solid var(--border);
  background: var(--bg-card); color: var(--muted);
  transition: all 0.2s;
  user-select: none;
}}
.pill.active {{
  background: linear-gradient(135deg, var(--a1), var(--a2));
  color: #fff; border-color: transparent;
  box-shadow: 0 3px 12px var(--glow);
}}

/* ── BADGES ── */
.badge {{
  display: inline-block; padding: 0.22rem 0.85rem; border-radius: 50px;
  font-size: 0.68rem; font-weight: 700; letter-spacing: 1.2px;
  text-transform: uppercase; margin-bottom: 0.8rem;
}}
.b1 {{ background: rgba(110,86,253,0.18); color: #a594ff; border: 1px solid rgba(110,86,253,0.4); }}
.b2 {{ background: rgba(59,158,255,0.18); color: #7ecaff; border: 1px solid rgba(59,158,255,0.4); }}
.b3 {{ background: rgba(0,212,200,0.18);  color: #40ede6; border: 1px solid rgba(0,212,200,0.4); }}
.b4 {{ background: rgba(247,92,141,0.18); color: #fc96b8; border: 1px solid rgba(247,92,141,0.4); }}

/* ── RESULT BOXES ── */
.section-hdr {{
  font-size: 1rem; font-weight: 700;
  display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.6rem;
}}
.result-box {{
  background: var(--bg-card2); border-left: 3px solid var(--a1);
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
  padding: 1.3rem 1.5rem; font-size: 0.88rem; line-height: 1.85;
  white-space: pre-wrap; word-break: break-word;
  font-family: 'Plus Jakarta Sans', sans-serif; color: var(--text);
  animation: fadeSlideIn 0.4s ease both;
}}
.result-box.c2 {{ border-left-color: var(--a2); }}
.result-box.c3 {{ border-left-color: var(--a3); }}
.result-box.c4 {{ border-left-color: var(--a4); }}
@keyframes fadeSlideIn {{
  from {{ opacity:0; transform: translateY(10px); }}
  to   {{ opacity:1; transform: translateY(0); }}
}}

/* ── STREAMLIT OVERRIDES ── */
div[data-testid="stFileUploader"] {{
  background: var(--bg-card2) !important;
  border: 2px dashed var(--a1) !important;
  border-radius: var(--radius) !important;
  padding: 1.4rem !important; transition: border-color 0.3s;
}}
div[data-testid="stFileUploader"]:hover {{ border-color: var(--a2) !important; }}
div[data-testid="stFileUploader"] * {{ color: var(--text) !important; }}

textarea, .stTextArea textarea {{
  background: var(--bg-card2) !important; color: var(--text) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
  font-family: 'Fira Code', monospace !important; font-size: 0.78rem !important;
}}

.stTextInput > div > div > input {{
  background: var(--bg-card2) !important; color: var(--text) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
  font-family: 'Plus Jakarta Sans', sans-serif !important;
  padding: 0.55rem 0.9rem !important;
}}

.stButton > button {{
  width: 100% !important; padding: 0.7rem 1rem !important;
  border-radius: var(--radius-sm) !important;
  font-family: 'Plus Jakarta Sans', sans-serif !important;
  font-weight: 700 !important; font-size: 0.88rem !important;
  border: 1.5px solid transparent !important; cursor: pointer !important;
  transition: all 0.22s ease !important;
  background: linear-gradient(135deg, var(--a1), var(--a2)) !important;
  color: #fff !important; box-shadow: 0 4px 18px var(--glow) !important;
}}
.stButton > button:hover {{ transform: translateY(-3px) !important; box-shadow: 0 10px 32px var(--glow) !important; }}
.stButton > button:active {{ transform: translateY(0px) !important; }}
.stButton > button:focus {{ outline: 2px solid var(--a2) !important; outline-offset: 2px !important; }}

.stDownloadButton > button {{
  background: linear-gradient(135deg, var(--a3), var(--a2)) !important;
  color: #0d0f1c !important; font-weight: 800 !important;
  border-radius: var(--radius-sm) !important; border: none !important;
  box-shadow: 0 4px 18px rgba(0,212,200,0.35) !important;
}}
.stDownloadButton > button:hover {{ transform: translateY(-3px) !important; box-shadow: 0 10px 30px rgba(0,212,200,0.5) !important; }}

[data-testid="stSidebar"] {{ background: var(--bg-sidebar) !important; border-right: 1px solid var(--border) !important; }}
[data-testid="stSidebar"] * {{ color: var(--text) !important; }}

.stSelectbox > div > div {{ background: var(--bg-card2) !important; border: 1px solid var(--border) !important; border-radius: var(--radius-sm) !important; color: var(--text) !important; }}
.stSpinner > div {{ border-top-color: var(--a1) !important; }}
div[data-testid="stAlert"] {{ border-radius: var(--radius-sm) !important; font-family: 'Plus Jakarta Sans', sans-serif !important; }}
.stProgress > div > div > div {{ background: linear-gradient(90deg, var(--a1), var(--a2)) !important; }}
.streamlit-expanderHeader {{ background: var(--bg-card2) !important; border-radius: var(--radius-sm) !important; color: var(--text) !important; font-family: 'Plus Jakarta Sans', sans-serif !important; }}
.streamlit-expanderContent {{ background: var(--bg-card2) !important; }}
[data-testid="stMetric"] {{ background: var(--bg-card2) !important; border: 1px solid var(--border) !important; border-radius: var(--radius-sm) !important; padding: 0.8rem 1rem !important; }}
[data-testid="stNumberInput"] input {{ background: var(--bg-card2) !important; color: var(--text) !important; border: 1px solid var(--border) !important; border-radius: var(--radius-sm) !important; font-family: 'Plus Jakarta Sans', sans-serif !important; }}
[data-testid="stSlider"] > div {{ color: var(--text) !important; }}
.stSlider .st-emotion-cache-1dp5vir {{ background: linear-gradient(90deg, var(--a1), var(--a2)) !important; }}

#MainMenu, footer {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent !important; }}

@media (max-width: 768px) {{
  .block-container {{ padding: 1rem 1rem 3rem !important; }}
  .hero-title {{ font-size: 1.9rem !important; }}
  .card {{ padding: 1.2rem !important; }}
  .result-box {{ font-size: 0.82rem !important; }}
  .settings-grid {{ grid-template-columns: 1fr !important; }}
}}
@media (max-width: 480px) {{
  .hero-logo {{ width: 64px; height: 64px; font-size: 1.8rem; }}
  .hero-title {{ font-size: 1.6rem !important; }}
  .hero-sub   {{ font-size: 0.8rem !important; }}
}}

hr {{ border-color: var(--border) !important; margin: 1.5rem 0 !important; }}
::-webkit-scrollbar {{ width: 6px; height: 6px; }}
::-webkit-scrollbar-track {{ background: var(--bg); }}
::-webkit-scrollbar-thumb {{ background: var(--a1); border-radius: 3px; }}
.kbd {{
  display: inline-block; background: var(--bg-card2);
  border: 1px solid var(--border); border-bottom-width: 2px;
  border-radius: 5px; padding: 0.1rem 0.45rem;
  font-size: 0.7rem; font-family: 'Fira Code', monospace; color: var(--a2);
}}
</style>
""", unsafe_allow_html=True)

# ── Keyboard shortcuts ────────────────────────────────────────────────
st.components.v1.html("""
<script>
(function() {
  const doc = window.parent.document;
  doc.addEventListener('keydown', function(e) {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault();
      const btns = doc.querySelectorAll('.stButton button');
      if (btns.length) btns[0].click();
    }
    if (e.key === 'Escape') { if (doc.activeElement) doc.activeElement.blur(); }
    if ((e.ctrlKey || e.metaKey) && e.key === 'd') {
      e.preventDefault();
      const dl = doc.querySelector('.stDownloadButton button');
      if (dl) dl.click();
    }
  });
})();
</script>
""", height=0)


# ─────────────────────────────────────────────────────────────────────
#  HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────────────

def get_groq_client(api_key: str) -> Groq:
    return Groq(api_key=api_key.strip())


def extract_text_from_pdf(uploaded_file) -> str:
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
        pages = [p.extract_text() for p in reader.pages if p.extract_text()]
        if not pages:
            raise ValueError("No readable text found. The PDF may be image/scan-based.")
        return "\n\n".join(p.strip() for p in pages)
    except Exception as exc:
        raise RuntimeError(f"PDF extraction failed → {exc}") from exc


def _llm(client: Groq, system: str, user: str, model: str, max_tokens: int = 2048) -> str:
    """Core LLM call — low temperature for accuracy, high max_tokens for depth."""
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user",   "content": user},
        ],
        temperature=0.4,   # lower = more precise, factual output
        max_tokens=max_tokens,
    )
    return resp.choices[0].message.content.strip()


def _chunk_text(text: str, chunk_size: int = 6000) -> list:
    """Split text into overlapping chunks so long PDFs aren't truncated."""
    words = text.split()
    chunks, i = [], 0
    while i < len(words):
        chunk = " ".join(words[i: i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - 300   # 300-word overlap for context continuity
    return chunks


# ─────────────────────────────────────────────────────────────────────
#  GENERATE SUMMARY
# ─────────────────────────────────────────────────────────────────────
def generate_summary(client, text, model, summary_length="medium", focus_topics=""):
    """
    Generate a rich academic summary.
    For long texts, first summarise each chunk then synthesise into one final summary.
    """
    length_map = {
        "short":  ("3–5 sentences", 600),
        "medium": ("8–12 sentences covering all major themes", 1000),
        "long":   ("15–20 sentences with detailed explanations of every major concept", 1800),
    }
    length_desc, max_tok = length_map.get(summary_length, length_map["medium"])
    topic_clause = f"\n- Prioritise these specific topics in your summary: {focus_topics}." if focus_topics.strip() else ""

    chunks = _chunk_text(text, 7000)

    # For short texts, single pass is fine
    if len(chunks) == 1:
        system = textwrap.dedent(f"""
            You are a PhD-level academic tutor and expert summariser.
            Your task: write a flowing, information-dense summary of the provided study material.

            LENGTH: {length_desc}.{topic_clause}

            REQUIREMENTS:
            - Start with a 1-sentence overview of what the material is about.
            - Cover every major concept, theory, definition, and finding present in the text.
            - Use precise academic language that a student can understand.
            - Include specific facts, numbers, names, or dates where they appear in the text.
            - End with 1 sentence on the overall significance or practical application.
            - Write in flowing prose paragraphs — NO bullet points.
        """)
        return _llm(client, system, f"Summarise this study material:\n\n{chunks[0]}", model, max_tok)

    # Multi-chunk: summarise each chunk then merge
    partial_summaries = []
    for idx, chunk in enumerate(chunks, 1):
        sys_chunk = textwrap.dedent(f"""
            You are an expert academic summariser.
            Summarise PART {idx} of {len(chunks)} of a study document in 4–6 detailed sentences.
            Capture every important concept, fact, definition, and finding.
            Be precise. Use academic language.{topic_clause}
        """)
        partial = _llm(client, sys_chunk, f"Summarise:\n\n{chunk}", model, 600)
        partial_summaries.append(f"[Part {idx}]\n{partial}")

    combined = "\n\n".join(partial_summaries)
    merge_system = textwrap.dedent(f"""
        You are an expert academic summariser.
        Below are partial summaries of different sections of a study document.
        Merge them into ONE cohesive, well-structured summary of {length_desc}.{topic_clause}

        REQUIREMENTS:
        - Remove repetition but keep ALL unique facts and concepts.
        - Write in flowing academic prose — NO bullet points.
        - Cover every major theme present across all parts.
        - Include specific facts, numbers, definitions where mentioned.
        - End with 1 sentence on overall significance.
    """)
    return _llm(client, merge_system, f"Merge these partial summaries:\n\n{combined}", model, max_tok)


# ─────────────────────────────────────────────────────────────────────
#  GENERATE DETAILED NOTES
# ─────────────────────────────────────────────────────────────────────
def generate_detailed_notes(client, text, model, focus_topics="", note_style="bullet"):
    """
    Generate deeply detailed, exam-ready study notes.
    Uses multi-pass: extract topics → generate deep notes per topic.
    """
    topic_clause = f"\nPrioritise these topics: {focus_topics}." if focus_topics.strip() else ""

    # ── Step 1: Extract all topic headings from the text ──────────────
    topics_system = textwrap.dedent(f"""
        You are an expert academic analyst.
        Read the study material and extract a flat list of ALL distinct topics,
        concepts, theories, and sections covered.{topic_clause}
        Return ONLY a numbered list like:
        1. Topic name
        2. Topic name
        ...
        List every topic — be thorough. Do not add any explanation.
    """)
    topics_raw = _llm(client, topics_system,
                      f"Extract all topics from:\n\n{text[:8000]}", model, 600)

    # ── Step 2: Generate deep notes for the full material ─────────────
    if note_style == "bullet":
        format_instructions = textwrap.dedent("""
        FORMAT — use this EXACT structure for every topic:

        ╔══════════════════════════════════════════════╗
        ║  📌 TOPIC: [Topic Name]
        ╚══════════════════════════════════════════════╝

        🔷 DEFINITION / OVERVIEW
           • [Clear 1–2 sentence definition or overview of the topic]

        🔷 KEY CONCEPTS & POINTS
           • [Point 1 — write a FULL sentence explaining the concept]
             ↳ Detail: [Deeper explanation, mechanism, or context]
             ↳ Example: [Concrete real-world or textbook example]
           • [Point 2]
             ↳ Detail: [...]
             ↳ Example: [...]
           • [Point 3] ... (cover ALL important points)

        🔷 IMPORTANT FACTS / NUMBERS / DATES
           • [Any specific data, statistics, formulas, or dates from the text]

        🔷 CONNECTIONS & RELATIONSHIPS
           • [How this topic links to other topics in the material]

        🔷 COMMON MISTAKES / EXAM TRAPS
           • [What students often get wrong about this topic]

        ─────────────────────────────────────────────────
        """)
    elif note_style == "numbered":
        format_instructions = textwrap.dedent("""
        FORMAT — use this EXACT numbered structure for every topic:

        ══════════════════════════════════════════════
        📌 TOPIC: [Topic Name]
        ══════════════════════════════════════════════

        1. DEFINITION
           1.1 [Clear definition in 1–2 full sentences]

        2. KEY CONCEPTS
           2.1 [Concept name] — [Full explanation sentence]
               ▸ Sub-detail: [Deeper explanation or mechanism]
               ▸ Example: [Concrete example]
           2.2 [Next concept] — [Full explanation]
               ▸ Sub-detail: [...]
           (cover ALL concepts thoroughly)

        3. IMPORTANT FACTS & DATA
           3.1 [Specific fact, formula, statistic, or date]
           3.2 [Another fact]

        4. HOW IT CONNECTS
           4.1 [Link to other topic or concept]

        5. EXAM WATCH
           5.1 [Common mistake or tricky exam point]

        ─────────────────────────────────────────────────
        """)
    else:  # Cornell
        format_instructions = textwrap.dedent("""
        FORMAT — Cornell Note style for every topic:

        ══════════════════════════════════════════════
        TOPIC: [Topic Name]
        ══════════════════════════════════════════════

        CUE / KEYWORD            │  NOTES
        ─────────────────────────┼──────────────────────────────────────────
        [Key term or concept]    │  [Full explanation — 2–3 sentences with
                                 │   details, mechanisms, and context]
        [Another term]           │  [Full explanation with example]
        [Formula / date / fact]  │  [What it means and why it matters]
        [Relationship / cause]   │  [How and why it works]
        [Common mistake]         │  [What to watch out for in exams]
        ─────────────────────────┴──────────────────────────────────────────

        📝 SUMMARY:
        [Write 3–4 sentences summarising the entire topic — what it is,
         why it matters, and the most important things to remember]

        ══════════════════════════════════════════════
        """)

    notes_system = textwrap.dedent(f"""
        You are an elite academic tutor who creates the most detailed, useful study notes possible.
        A student's exam performance depends entirely on the quality of your notes.{topic_clause}

        CRITICAL RULES:
        ✅ Cover EVERY concept, definition, fact, process, and relationship in the text.
        ✅ Each key point must be a FULL SENTENCE — not just a label or a word.
        ✅ Always include a concrete example or application for each concept.
        ✅ Include ALL specific numbers, dates, names, formulas mentioned in the text.
        ✅ Show relationships between concepts (cause/effect, compare/contrast).
        ✅ Flag tricky or commonly confused points under "Common Mistakes / Exam Traps".
        ❌ Never write vague one-word bullets like "• Photosynthesis" — always explain.
        ❌ Never skip a concept because it seems minor.

        TOPICS FOUND IN THIS MATERIAL:
        {topics_raw}

        {format_instructions}

        Generate complete, deep notes for ALL topics listed above using the format shown.
        After all topics, add:

        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        ⚡ QUICK REVISION — KEY TAKEAWAYS
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        • [Most important point 1 — must-know for exam]
        • [Most important point 2]
        • [Most important point 3]
        • [Most important point 4]
        • [Most important point 5]

        🧠 MEMORY TRICKS
        • [Mnemonic or trick for remembering concept 1]
        • [Mnemonic or trick for concept 2]
        • [Mnemonic or trick for concept 3]
    """)

    chunks = _chunk_text(text, 6500)

    if len(chunks) == 1:
        return _llm(client, notes_system,
                    f"Generate complete deep notes from:\n\n{chunks[0]}", model, 4096)

    # Multi-chunk: generate notes per chunk, then merge
    all_notes = []
    for idx, chunk in enumerate(chunks, 1):
        chunk_system = textwrap.dedent(f"""
            You are an elite academic note-taker.{topic_clause}
            Generate DEEP, DETAILED study notes for PART {idx} of {len(chunks)} of this material.
            {format_instructions}
            Rules: Full sentences for every point. Include examples. Cover ALL concepts.
        """)
        notes_part = _llm(client, chunk_system,
                          f"Generate deep notes for this section:\n\n{chunk}", model, 4096)
        all_notes.append(notes_part)

    # Merge and add revision section
    merged = "\n\n".join(all_notes)
    merge_sys = textwrap.dedent(f"""
        You are an expert academic editor.
        Below are notes from different sections of a study document.
        Merge them into ONE clean, well-organised set of notes.{topic_clause}
        - Remove duplicate sections for the same topic (keep the most detailed version).
        - Keep ALL unique topics and facts.
        - Preserve the structured format throughout.
        - After the merged notes, add:

        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        ⚡ QUICK REVISION — KEY TAKEAWAYS
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        • [Most important point 1]
        • [Most important point 2]
        • [Most important point 3]
        • [Most important point 4]
        • [Most important point 5]

        🧠 MEMORY TRICKS
        • [Mnemonic 1]
        • [Mnemonic 2]
        • [Mnemonic 3]
    """)
    return _llm(client, merge_sys,
                f"Merge and organise these notes:\n\n{merged[:10000]}", model, 4096)


# ─────────────────────────────────────────────────────────────────────
#  GENERATE MCQs
# ─────────────────────────────────────────────────────────────────────
def generate_mcqs(client, text, model, num_mcqs=5, difficulty="mixed", focus_topics=""):
    """Generate high-quality MCQs with plausible distractors and detailed explanations."""
    topic_clause = f"Focus ALL questions on these topics: {focus_topics}.\n" if focus_topics.strip() else ""
    diff_map = {
        "easy":   "Questions test direct recall of definitions and basic facts. Options should be clearly distinguishable.",
        "medium": "Questions test conceptual understanding and require students to apply or interpret knowledge.",
        "hard":   "Questions test analysis, evaluation, and application to novel scenarios. All distractors must be highly plausible.",
        "mixed":  f"Vary difficulty evenly: roughly {max(1, num_mcqs//3)} easy recall, {max(1, num_mcqs//3)} conceptual, {max(1, num_mcqs - 2*(num_mcqs//3))} analytical/application.",
    }
    diff_desc = diff_map.get(difficulty, diff_map["mixed"])

    system = textwrap.dedent(f"""
        You are a senior university exam paper setter with 20 years of experience.
        {topic_clause}
        Generate exactly {num_mcqs} high-quality multiple-choice questions from the study material.

        DIFFICULTY GUIDELINE: {diff_desc}

        Use this EXACT format for EVERY question — no exceptions:

        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        Q[N]. [Question — write a complete, unambiguous question sentence]

           A) [Option — plausible, specific, not obviously wrong]
           B) [Option — plausible, specific]
           C) [Option — plausible, specific]
           D) [Option — plausible, specific]

        ✅ Correct Answer: [Letter]) [Option text]
        📖 Explanation: [2–3 sentences explaining WHY this is correct AND why the main distractor(s) are wrong]
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

        QUALITY RULES:
        • Every question must test something genuinely important from the material.
        • No trick questions, no "all of the above" or "none of the above".
        • All 4 options must be grammatically consistent and similar in length.
        • Distractors must be plausible misconceptions — not obviously wrong.
        • Explanations must reference the study material specifically.
        • Cover different topics across the {num_mcqs} questions — don't repeat the same concept.
        • Number questions Q1 through Q{num_mcqs}.
    """)
    return _llm(client, system,
                f"Create {num_mcqs} high-quality MCQs from:\n\n{text[:8000]}",
                model, min(400 * num_mcqs, 4096))


# ─────────────────────────────────────────────────────────────────────
#  GENERATE VIVA QUESTIONS
# ─────────────────────────────────────────────────────────────────────
def generate_viva(client, text, model, num_viva=5, difficulty="mixed", focus_topics=""):
    """Generate deep viva questions with comprehensive model answers."""
    topic_clause = f"Focus ALL questions on these topics: {focus_topics}.\n" if focus_topics.strip() else ""
    diff_map = {
        "easy":   "Questions ask students to define, describe, or list. Answers should demonstrate basic understanding.",
        "medium": "Questions ask students to explain mechanisms, compare concepts, or describe processes in detail.",
        "hard":   "Questions require critical analysis, evaluation of trade-offs, application to unseen scenarios, or synthesis across topics.",
        "mixed":  f"Vary depth: {max(1, num_viva//3)} definition/recall, {max(1, num_viva//3)} explanation/comparison, {max(1, num_viva - 2*(num_viva//3))} analysis/synthesis.",
    }
    diff_desc = diff_map.get(difficulty, diff_map["mixed"])

    system = textwrap.dedent(f"""
        You are a strict, thorough PhD viva examiner at a top university.
        {topic_clause}
        Generate exactly {num_viva} viva (oral exam) questions from the study material.

        DIFFICULTY GUIDELINE: {diff_desc}

        Use this EXACT format for EVERY question — no exceptions:

        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        Q[N]. [Viva question — open-ended, thought-provoking, cannot be answered with yes/no]

        💡 MODEL ANSWER:
        [Write a comprehensive model answer of 5–8 sentences.
         Structure it as: (1) direct answer, (2) explanation of the mechanism or reasoning,
         (3) specific example or evidence from the material, (4) any important caveats,
         nuances, or exceptions, (5) connection to broader context or significance.]

        🎯 EXAMINER NOTES — What a strong answer includes:
           ✓ [Key point the student must mention — with brief detail]
           ✓ [Another key point]
           ✓ [Another key point]
           ✗ Common mistake: [What weak students say — and why it's wrong]
        ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

        QUALITY RULES:
        • Every question must probe deep understanding — not surface recall.
        • Questions must start with: "Explain...", "How does...", "Why...", "Compare...",
          "Analyse...", "What is the significance of...", "Describe the mechanism of...",
          "What would happen if...", "How would you distinguish between..."
        • Model answers must be detailed enough that a student could use them to study.
        • Cover {num_viva} DIFFERENT topics — do not repeat the same concept.
        • Number questions Q1 through Q{num_viva}.
    """)
    return _llm(client, system,
                f"Generate {num_viva} deep viva questions with full model answers from:\n\n{text[:8000]}",
                model, min(500 * num_viva, 4096))


def build_download(filename, summary, notes, mcqs, viva, settings):
    div = "═" * 65
    settings_str = (
        f"  Summary length : {settings.get('summary_length','medium').title()}\n"
        f"  Note style     : {settings.get('note_style','bullet').title()}\n"
        f"  MCQ count      : {settings.get('num_mcqs', 5)}\n"
        f"  Viva count     : {settings.get('num_viva', 5)}\n"
        f"  Difficulty     : {settings.get('difficulty','mixed').title()}\n"
        + (f"  Focus topics   : {settings.get('focus_topics','')}\n" if settings.get('focus_topics') else "")
    )
    return f"""{div}
  NoteIQ – COMPLETE STUDY NOTES REPORT
  Source file : {filename}
  Generated   : {time.strftime('%Y-%m-%d %H:%M:%S')}
{div}
  GENERATION SETTINGS
{div}
{settings_str}
📝  SUMMARY
{div}
{summary or '(Not generated)'}


📋  DETAILED NOTES
{div}
{notes or '(Not generated)'}


❓  MULTIPLE CHOICE QUESTIONS (MCQs)
{div}
{mcqs or '(Not generated)'}


🎤  VIVA QUESTIONS & MODEL ANSWERS
{div}
{viva or '(Not generated)'}

{div}
Generated by NoteIQ  |  Powered by Groq LLM
{div}""".strip()


# ─────────────────────────────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div style="text-align:center; padding:1rem 0 1.6rem;">
      <div style="width:60px;height:60px;margin:0 auto 0.8rem;
        background:linear-gradient(135deg,{T['accent1']},{T['accent2']});
        border-radius:18px;display:flex;align-items:center;
        justify-content:center;font-size:1.8rem;
        box-shadow:0 8px 30px {T['glow']};">📚</div>
      <div style="font-size:1.25rem;font-weight:800;
        background:linear-gradient(90deg,{T['accent1']},{T['accent2']});
        -webkit-background-clip:text;-webkit-text-fill-color:transparent;">NoteIQ</div>
      <div style="font-size:0.68rem;color:{T['text_muted']};
        letter-spacing:1.2px;margin-top:3px;text-transform:uppercase;">
        Your AI-powered notes companion</div>
    </div>
    """, unsafe_allow_html=True)

    col_l, col_r = st.columns([3, 1])
    with col_l:
        st.markdown("<span style='font-weight:600;font-size:0.85rem;'>🌙 Night Mode</span>", unsafe_allow_html=True)
    with col_r:
        if st.button("🌙" if st.session_state.dark_mode else "☀️", key="toggle_mode"):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

    st.markdown("---")
    st.markdown(f"<span style='font-size:0.82rem;font-weight:600;color:{T['accent2']};'>⚙️ CONFIGURATION</span>", unsafe_allow_html=True)

    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if api_key:
        st.success("✅ API key loaded from .env")
    else:
        st.error("❌ GROQ_API_KEY not found")
        st.info("Add GROQ_API_KEY=gsk_xxxx to your .env file and restart.")

    model = st.selectbox(
        "LLM Model",
        options=[
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
            "qwen/qwen3-32b",
            "moonshotai/kimi-k2-instruct-0905",
        ],
        index=0,
        help="llama-3.3-70b → best quality | llama-3.1-8b → fastest",
    )

    st.markdown("---")
    st.markdown(f"""
    <div style="font-size:0.78rem;color:{T['text_muted']};line-height:2.2;">
      <b style="color:{T['accent2']};">⌨️ KEYBOARD SHORTCUTS</b><br>
      <span class="kbd">Ctrl+Enter</span> → Run first action<br>
      <span class="kbd">Ctrl+D</span> → Download results<br>
      <span class="kbd">Esc</span> → Unfocus / close
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown(f"""
    <div style="font-size:0.78rem;color:{T['text_muted']};line-height:2.1;">
      <b style="color:{T['accent1']};">✨ FEATURES</b><br>
      📄 PDF Text Extraction<br>
      🎛️ Custom Summary Length<br>
      📋 3 Note Styles (Bullet/Numbered/Cornell)<br>
      ❓ Custom MCQ Count + Difficulty<br>
      🎤 Custom Viva Count + Difficulty<br>
      🎯 Topic-Focused Generation<br>
      💾 One-click .txt Download<br>
      🌙 Dark / Light Mode
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.caption("Built with ❤️  NoteIQ · Streamlit · Groq · PyPDF2")


# ─────────────────────────────────────────────────────────────────────
#  MAIN CONTENT
# ─────────────────────────────────────────────────────────────────────

st.markdown(f"""
<div class="hero">
  <div class="hero-logo">📖</div>
  <h1 class="hero-title">NoteIQ — AI Study Notes</h1>
  <p class="hero-sub">Upload a PDF · Customize your preferences · Generate smart study material</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────
#  STEP 1 — UPLOAD
# ─────────────────────────────────────────────────────────────────────
st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<span class="badge b1">📤 STEP 1 — UPLOAD</span>', unsafe_allow_html=True)
st.markdown("<div style='font-size:1.05rem;font-weight:700;margin-bottom:0.8rem;'>Upload Your PDF Document</div>", unsafe_allow_html=True)

uploaded_file = st.file_uploader(
    "Drag & drop or click to browse",
    type=["pdf"],
    help="Accepts text-based PDFs.",
    label_visibility="collapsed",
)

if uploaded_file:
    if uploaded_file.name != st.session_state.filename:
        st.session_state.update({"summary":"","notes":"","mcqs":"","viva":"","filename":uploaded_file.name,"pdf_text":""})

    c1, c2, c3 = st.columns(3)
    with c1: st.metric("📄 File", uploaded_file.name[:28] + ("…" if len(uploaded_file.name)>28 else ""))
    with c2: st.metric("📦 Size", f"{uploaded_file.size/1024:.1f} KB")
    with c3: st.metric("🗂️ Type", "PDF Document")

    if not st.session_state.pdf_text:
        with st.spinner("🔍 Extracting text from PDF…"):
            try:
                uploaded_file.seek(0)
                st.session_state.pdf_text = extract_text_from_pdf(uploaded_file)
                st.success(f"✅ Extracted {len(st.session_state.pdf_text):,} characters from {uploaded_file.name}")
            except RuntimeError as e:
                st.error(f"❌ {e}")
                st.session_state.pdf_text = ""

    if st.session_state.pdf_text:
        with st.expander("👁️  Preview extracted text", expanded=False):
            st.text_area("", st.session_state.pdf_text[:1500] + "\n\n[… truncated …]", height=200, label_visibility="collapsed")

st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────
#  STEP 2 — CUSTOMIZE PREFERENCES
# ─────────────────────────────────────────────────────────────────────
st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<span class="badge b2">🎛️ STEP 2 — CUSTOMIZE</span>', unsafe_allow_html=True)
st.markdown("<div style='font-size:1.05rem;font-weight:700;margin-bottom:1rem;'>Set Your Generation Preferences</div>", unsafe_allow_html=True)

# ── Row 1: Summary + Notes ──
col_sum, col_notes = st.columns(2)

with col_sum:
    st.markdown(f"<div class='setting-label'>📝 Summary Length</div>", unsafe_allow_html=True)
    summary_length = st.radio(
        "Summary Length",
        options=["short", "medium", "long"],
        index=1,
        horizontal=True,
        label_visibility="collapsed",
        help="Short = 3–4 sentences | Medium = 5–8 | Long = 10–15",
    )

with col_notes:
    st.markdown(f"<div class='setting-label'>📋 Note Style</div>", unsafe_allow_html=True)
    note_style = st.radio(
        "Note Style",
        options=["bullet", "numbered", "cornell"],
        index=0,
        horizontal=True,
        label_visibility="collapsed",
        help="Bullet = classic • points | Numbered = 1.1 hierarchy | Cornell = cue/note/summary",
    )

st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

# ── Row 2: MCQ + Viva counts ──
col_mcq1, col_mcq2, col_viva1, col_viva2 = st.columns(4)

with col_mcq1:
    st.markdown(f"<div class='setting-label'>❓ Number of MCQs</div>", unsafe_allow_html=True)
    num_mcqs = st.number_input("MCQs", min_value=1, max_value=30, value=5, step=1, label_visibility="collapsed")

with col_mcq2:
    st.markdown(f"<div class='setting-label'>❓ MCQ Difficulty</div>", unsafe_allow_html=True)
    mcq_difficulty = st.selectbox("MCQ Difficulty", options=["mixed","easy","medium","hard"], index=0, label_visibility="collapsed")

with col_viva1:
    st.markdown(f"<div class='setting-label'>🎤 Number of Viva Qs</div>", unsafe_allow_html=True)
    num_viva = st.number_input("Viva", min_value=1, max_value=20, value=5, step=1, label_visibility="collapsed")

with col_viva2:
    st.markdown(f"<div class='setting-label'>🎤 Viva Difficulty</div>", unsafe_allow_html=True)
    viva_difficulty = st.selectbox("Viva Difficulty", options=["mixed","easy","medium","hard"], index=0, label_visibility="collapsed")

st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

# ── Topic Focus ──
st.markdown(f"<div class='setting-label'>🎯 Focus on Specific Topics (optional)</div>", unsafe_allow_html=True)
focus_topics = st.text_input(
    "Focus Topics",
    placeholder="e.g.  photosynthesis, cell division, DNA replication  (comma-separated)",
    label_visibility="collapsed",
    help="Leave blank to cover the entire PDF. Enter specific topics to focus generation on those areas.",
)

# ── What to generate ──
st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
st.markdown(f"<div class='setting-label'>✅ Select What to Generate</div>", unsafe_allow_html=True)
sel_col1, sel_col2, sel_col3, sel_col4 = st.columns(4)
with sel_col1: do_summary = st.checkbox("📝 Summary",      value=True)
with sel_col2: do_notes   = st.checkbox("📋 Notes",        value=True)
with sel_col3: do_mcqs    = st.checkbox("❓ MCQs",         value=True)
with sel_col4: do_viva    = st.checkbox("🎤 Viva Qs",      value=True)

st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────
#  STEP 3 — GENERATE
# ─────────────────────────────────────────────────────────────────────
if st.session_state.pdf_text and api_key:

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<span class="badge b3">🤖 STEP 3 — GENERATE</span>', unsafe_allow_html=True)

    # Summary of chosen settings
    selected = []
    if do_summary: selected.append(f"Summary ({summary_length})")
    if do_notes:   selected.append(f"Notes ({note_style})")
    if do_mcqs:    selected.append(f"{num_mcqs} MCQs ({mcq_difficulty})")
    if do_viva:    selected.append(f"{num_viva} Viva Qs ({viva_difficulty})")

    if selected:
        st.markdown(f"""
        <div style="font-size:0.82rem;color:{T['text_muted']};margin-bottom:1rem;line-height:1.9;">
          Will generate: &nbsp;
          {'&nbsp; · &nbsp;'.join(f'<b style="color:{T["accent2"]};">{s}</b>' for s in selected)}
          {'&nbsp; · &nbsp;<b style="color:' + T["accent3"] + ';">Focus: ' + focus_topics + '</b>' if focus_topics.strip() else ''}
        </div>
        """, unsafe_allow_html=True)

    gen_btn = st.button("⚡ Generate Now", key="btn_generate", help="Ctrl+Enter to trigger")
    st.markdown('</div>', unsafe_allow_html=True)

    if gen_btn:
        if not any([do_summary, do_notes, do_mcqs, do_viva]):
            st.warning("⚠️ Please select at least one section to generate.")
        else:
            try:
                client = get_groq_client(api_key)
                text = st.session_state.pdf_text

                if do_summary:
                    with st.spinner("📝 Generating summary (analysing document…)"):
                        st.session_state.summary = generate_summary(client, text, model, summary_length, focus_topics)

                if do_notes:
                    with st.spinner("📋 Building deep notes — extracting topics then generating full notes (this may take 20–40s for long PDFs)…"):
                        st.session_state.notes = generate_detailed_notes(client, text, model, focus_topics, note_style)

                if do_mcqs:
                    with st.spinner(f"❓ Generating {num_mcqs} high-quality MCQs ({mcq_difficulty})…"):
                        st.session_state.mcqs = generate_mcqs(client, text, model, num_mcqs, mcq_difficulty, focus_topics)

                if do_viva:
                    with st.spinner(f"🎤 Generating {num_viva} deep viva questions ({viva_difficulty})…"):
                        st.session_state.viva = generate_viva(client, text, model, num_viva, viva_difficulty, focus_topics)

                st.success("✅ Generation complete! Scroll down to view results.")

            except Exception as exc:
                st.error(f"❌ Groq API Error → {exc}")
                st.info("💡 Check your API key, model availability, or rate limits.")

elif st.session_state.pdf_text and not api_key:
    st.error("❌ GROQ_API_KEY not found in .env file. Add it and restart.")
elif not uploaded_file:
    st.info("⬆️  Upload a PDF in Step 1 to get started.")

# ─────────────────────────────────────────────────────────────────────
#  RESULTS
# ─────────────────────────────────────────────────────────────────────
has_any = any([st.session_state.summary, st.session_state.notes, st.session_state.mcqs, st.session_state.viva])

if has_any:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<span class="badge b3">📊 STEP 4 — RESULTS</span>', unsafe_allow_html=True)
    st.markdown(f"<div style='font-size:1.05rem;font-weight:700;margin-bottom:0.4rem;'>Generated Study Material</div>", unsafe_allow_html=True)
    st.markdown(f"<div style='font-size:0.8rem;color:{T['text_muted']};margin-bottom:1.2rem;'>Source: <b>{st.session_state.filename}</b></div>", unsafe_allow_html=True)

    if st.session_state.summary:
        with st.expander("📝  Summary", expanded=True):
            st.markdown('<div class="section-hdr"><span>📝</span> Summary</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="result-box">{st.session_state.summary}</div>', unsafe_allow_html=True)

    if st.session_state.notes:
        with st.expander("📋  Detailed Notes", expanded=True):
            st.markdown('<div class="section-hdr"><span>📋</span> Study Notes</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="result-box c2">{st.session_state.notes}</div>', unsafe_allow_html=True)

    if st.session_state.mcqs:
        with st.expander(f"❓  MCQs", expanded=True):
            st.markdown(f'<div class="section-hdr"><span>❓</span> Multiple Choice Questions</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="result-box c3">{st.session_state.mcqs}</div>', unsafe_allow_html=True)

    if st.session_state.viva:
        with st.expander(f"🎤  Viva Questions & Answers", expanded=True):
            st.markdown(f'<div class="section-hdr"><span>🎤</span> Viva Q&A</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="result-box c4">{st.session_state.viva}</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # ── DOWNLOAD ──
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<span class="badge b4">💾 STEP 5 — DOWNLOAD</span>', unsafe_allow_html=True)

    settings_used = {
        "summary_length": summary_length,
        "note_style":     note_style,
        "num_mcqs":       num_mcqs,
        "num_viva":       num_viva,
        "difficulty":     f"MCQ:{mcq_difficulty} / Viva:{viva_difficulty}",
        "focus_topics":   focus_topics,
    }
    report_text = build_download(
        st.session_state.filename,
        st.session_state.summary,
        st.session_state.notes,
        st.session_state.mcqs,
        st.session_state.viva,
        settings_used,
    )

    dl1, dl2 = st.columns([3, 1])
    with dl1:
        st.markdown(f"""
        <div style="font-size:0.88rem;color:{T['text_muted']};line-height:1.8;">
          📄 &nbsp;Report ready &nbsp;·&nbsp; {len(report_text):,} characters &nbsp;·&nbsp;
          <span class="kbd">Ctrl+D</span> to download
        </div>
        """, unsafe_allow_html=True)
    with dl2:
        st.download_button(
            label="💾  Download Report",
            data=report_text.encode("utf-8"),
            file_name=f"NoteIQ_{st.session_state.filename.replace('.pdf','')}.txt",
            mime="text/plain",
            key="dl_btn",
        )
    st.markdown('</div>', unsafe_allow_html=True)

# ── FOOTER ──
st.markdown(f"""
<div style="text-align:center;padding:2.5rem 0 1rem;font-size:0.75rem;color:{T['text_muted']};letter-spacing:0.4px;">
  <b style="color:{T['accent1']};">NoteIQ</b> — Built with ❤️ using
  <b style="color:{T['accent2']};">Streamlit</b> ·
  <b style="color:{T['accent2']};">Groq LLM</b> ·
  <b style="color:{T['accent3']};">PyPDF2</b>
  &nbsp;|&nbsp; NoteIQ © 2025
</div>
""", unsafe_allow_html=True)