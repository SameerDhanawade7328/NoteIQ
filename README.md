# 📚 StudyPal AI — Smart Study Notes Generator

> Upload any PDF → Get an AI-powered summary, detailed bullet notes, MCQs, and viva Q&A in seconds.
> Built with **Python · Streamlit · Groq LLM · PyPDF2**

---

## 🖥️  Live Preview Features

| Feature | Details |
|---|---|
| 🌙 Night / Day Mode | Toggle in sidebar |
| 📱 Mobile Responsive | Works on phones & tablets |
| ⌨️  Keyboard Shortcuts | `Ctrl+Enter` · `Ctrl+D` · `Esc` |
| 📄 PDF Extraction | Text-based PDFs via PyPDF2 |
| 🤖 LLM Models | llama3-70b · llama3-8b · mixtral · gemma2 |
| 💾 Download | Full .txt report |

---

## ⚡ Quick Start (5 steps)

### Step 1 — Clone / Download

```bash
git clone https://github.com/your-repo/studypal-ai.git
cd studypal-ai
```

Or just put `app.py`, `requirements.txt`, and `.env` in the same folder.

---

### Step 2 — Create a Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

---

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

---

### Step 4 — Add Your Groq API Key

**Option A — .env file (recommended)**
```bash
cp .env.example .env
# Open .env and replace with your real key:
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Option B — Environment variable**
```bash
# Linux / macOS
export GROQ_API_KEY="gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# Windows CMD
set GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Windows PowerShell
$env:GROQ_API_KEY="gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

**Option C — Paste in sidebar** (for quick testing only — not saved between sessions)

> 🔑 Get your FREE API key at **https://console.groq.com** → API Keys → Create API Key

---

### Step 5 — Run the App

```bash
streamlit run app.py
```

The browser opens automatically at **http://localhost:8501**

---

## 📂 Project Structure

```
studypal-ai/
│
├── app.py              ← Main Streamlit application
├── requirements.txt    ← Python dependencies
├── .env.example        ← Template for API key
├── .env                ← Your API key (DO NOT commit this)
└── README.md           ← This file
```

---

## ⌨️  Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl + Enter` | Run the first Generate button |
| `Ctrl + D` | Download the results report |
| `Esc` | Unfocus current element |

---

## 🤖 Available Models

| Model | Speed | Quality | Context |
|---|---|---|---|
| `llama3-70b-8192` | Medium | ⭐⭐⭐⭐⭐ Best | 8K tokens |
| `llama3-8b-8192`  | Fast ⚡ | ⭐⭐⭐ Good | 8K tokens |
| `mixtral-8x7b-32768` | Medium | ⭐⭐⭐⭐ Great | 32K tokens |
| `gemma2-9b-it` | Fast ⚡ | ⭐⭐⭐ Good | 8K tokens |

> 💡 Use **mixtral** for very long PDFs (more context window).  
> 💡 Use **llama3-70b** for the best quality output.

---

## 💡 Important Points

1. **PDF Type** — Only text-based PDFs work. Scanned/image PDFs need OCR first.
2. **PDF Length** — Up to ~20 pages recommended for best LLM results (token limits).
3. **Rate Limits** — Groq free tier has generous limits but may throttle during heavy use.
4. **Session State** — Results persist within a session; uploading a new PDF resets all outputs.
5. **API Key Safety** — Never commit your `.env` file. Add it to `.gitignore`.
6. **Night Mode** — Toggle the moon icon in the sidebar; preference is saved per session.

---

## 🔒 Security Notes

```gitignore
# Add to .gitignore
.env
__pycache__/
venv/
*.pyc
```

---

## 🙋 Troubleshooting

| Problem | Solution |
|---|---|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| `AuthenticationError` | Check your GROQ_API_KEY is correct |
| `No text found in PDF` | PDF is image/scanned — use a text-based PDF |
| App runs slow | Switch to `llama3-8b-8192` model |
| Port already in use | Run `streamlit run app.py --server.port 8502` |

---

## 🛠️  Tech Stack

- **[Streamlit](https://streamlit.io)** — UI framework
- **[Groq](https://groq.com)** — Ultra-fast LLM inference  
- **[PyPDF2](https://pypdf2.readthedocs.io)** — PDF text extraction
- **[python-dotenv](https://pypi.org/project/python-dotenv/)** — Environment variable management

---

*StudyPal AI © 2025 — Your pocket guide for school 📚*
