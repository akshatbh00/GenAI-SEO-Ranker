# 🔍 Website SEO Auditor

An AI-powered website ranking auditor built with Python and Claude API.
Scrapes any website URL and audits it against a custom set of SEO guideline
documents — outputting a structured report of exactly why the site may not
be ranking on search engines.

> **100% grounded in your documents** — Claude is strictly instructed to
> only use your guideline files as its knowledge source. No outside SEO
> advice, no hallucinations.

---

## How It Works
```
Startup (once):
  Korey-Lecture/*.txt  →  Ingestion  →  Chunking  →  TF-IDF Index

Per audit:
  URL  →  Scraper  →  Retriever (top 20 relevant chunks)  →  Claude API  →  Report
```

1. All guideline documents are **loaded once** at startup
2. They are split into overlapping chunks and indexed with TF-IDF
3. You enter a website URL — the scraper extracts all SEO signals
4. The retriever finds the most relevant guideline chunks for that site
5. Claude compares the website against those chunks and outputs issues

---

## Project Structure
```
website_auditor/
│
├── website_auditor.py         ← entry point, run this
├── requirements.txt
├── .env                       ← your API key goes here
│
├── Korey-Lecture/             ← your .txt guideline documents (read-only)
│   ├── lecture-1.txt
│   ├── lecture-2.txt
│   └── ... (85 files)
│
├── data_processing/           ← document pipeline (runs once at startup)
│   ├── document_loader.py     ← INGESTION  : reads all .txt files
│   ├── chunker.py             ← CHUNKING   : splits into 1500-char chunks
│   └── retriever.py           ← RETRIEVAL  : TF-IDF scoring, top-k chunks
│
├── src/                       ← per-audit pipeline
│   ├── scraper.py             ← fetches URL, extracts SEO signals
│   ├── auditor.py             ← builds prompt, calls Claude API
│   └── report_writer.py       ← saves timestamped .txt reports
│
└── reports/                   ← audit reports saved here (auto-created)
```

---

## Setup

### 1. Clone the repository
```bash
git clone https://github.com/your-username/website-auditor.git
cd website-auditor
```

### 2. Create and activate a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add your Anthropic API key
Create a `.env` file in the project root:
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```
Get your key from: https://console.anthropic.com/

### 5. Add your guideline documents
Place all your `.txt` guideline files inside the `Korey-Lecture/` folder.

### 6. Run
```bash
python website_auditor.py
```

---

## Usage
```
============================================================
   WEBSITE SEO AUDITOR  —  Powered by Claude API
============================================================

📂 [INGESTION] Loading 85 file(s) from './Korey-Lecture' ...
✂️  [CHUNKING] chunk_size=1500 chars  |  overlap=200 chars
🔍 [RETRIEVAL] TF-IDF index built over 312 chunks

✅ Ready — docs loaded, chunked, indexed.

------------------------------------------------------------
🔗 Enter website URL to audit (or 'quit' to exit): example.com

🌐 [SCRAPER] Fetching: https://example.com
🤖 [AUDITOR] Sending to Claude API ...

════════════════════════════════════════════
WEBSITE AUDIT REPORT
════════════════════════════════════════════

🔴 CRITICAL ISSUES
1. Missing Meta Description
   • Problem:   No meta description tag found
   • Guideline: lecture-4.txt — every page must have a meta description
   • Fix:       Add a <meta name="description"> tag with 150–160 chars

🟡 MODERATE ISSUES
...

✅ PASSED
...

📋 SUMMARY
...
```

Docs are loaded **once**. You can audit as many URLs as you want in a
single session without reloading.

---

## What Gets Scraped

| Signal | Description |
|---|---|
| Title tag | Text + character length |
| Meta description | Text + character length |
| Meta keywords | Keyword tag content |
| Robots meta | Index/noindex directives |
| Canonical URL | Canonical tag presence |
| Open Graph tags | og:title, og:description, og:image, og:type |
| Twitter Card | twitter:card, twitter:title |
| Headings | All H1–H4 tags |
| Images | Total count + missing alt text |
| Links | Internal + external link counts |
| Schema.org | Structured data block count |
| HTTPS | Secure connection check |
| Page size | HTML size in KB |
| HTML lang | Language attribute |
| Body text | First 4000 chars of visible content |

---

## Output Report Format
```
🔴 CRITICAL ISSUES   — violates key ranking guidelines, fix immediately
🟡 MODERATE ISSUES   — hurts ranking but not catastrophic
🟢 MINOR ISSUES      — small improvements recommended
✅ PASSED            — guidelines the website already meets
📋 SUMMARY           — overall assessment
```

Every issue includes the **source document filename** so you know
exactly which guideline was violated.

---

## Tuning

**Retrieve more chunks per audit** (more context, higher token cost):
```python
# website_auditor.py
relevant_chunks = retriever.get_relevant_chunks(website_str, top_k=30)
```

**Change chunk size** (larger = more context per chunk):
```python
# website_auditor.py
chunks = chunk_documents(docs, chunk_size=2000, overlap=300)
```

---

## Tech Stack

- [Claude API](https://www.anthropic.com/) — `claude-sonnet-4-20250514`
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) — HTML parsing
- [Requests](https://requests.readthedocs.io/) — HTTP fetching
- [python-dotenv](https://pypi.org/project/python-dotenv/) — environment variables
- TF-IDF retrieval — built from scratch, no external vector DB needed

---

## License

Apache License 2.0
