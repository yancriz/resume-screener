# 🤖 AI Resume Screener

An NLP-powered resume screening tool that automatically ranks candidates
by comparing their resumes against a job description using **TF-IDF cosine
similarity**, **keyword matching**, and **bigram phrase analysis**.

---

## 🚀 Live Demo

| Interface | URL |
|-----------|-----|
| Streamlit | Deploy on [Streamlit Cloud](https://resumescreener-6wrfyc4feier2awxnumuk8.streamlit.app) |
| Flask     | Deploy on [Render](https://ai-resume-screener-r16p.onrender.com) |

---

## ✨ Features

- 📄 Upload multiple PDF and DOCX resumes simultaneously
- 📋 Paste any job description for comparison
- 🧠 Three-method NLP scoring engine:
  - **Keyword Match** (50%) — direct skill coverage
  - **TF-IDF Cosine** (30%) — topic-level similarity
  - **Bigram Phrases** (20%) — multi-word skill detection
- 📊 Ranked results table with color-coded match levels
- 🏷️ Matched keyword highlights per candidate
- ⬇️ Download results as CSV
- 🌐 Two interfaces: Streamlit (data science) + Flask (web app)

---

## 🏗️ Architecture

```
resume_screener/
│
├── modules/                  ← Core logic (shared by both interfaces)
│   ├── parser.py             ← PDF/DOCX text extraction
│   ├── scorer.py             ← NLP scoring engine
│   └── utils.py              ← Helper functions
│
├── streamlit_app.py          ← Streamlit UI
│
├── flask_app/                ← Flask web app
│   ├── app.py                ← Routes & API
│   ├── templates/index.html  ← Frontend HTML
│   └── static/               ← CSS + JS
│
├── config.py                 ← Centralized settings
├── requirements.txt          ← Dependencies
├── diagnose.py               ← Debug tool
└── fix_ssl.py                ← Mac NLTK SSL fix
```

---

## ⚙️ Installation

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/resume_screener.git
cd resume_screener

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Fix NLTK SSL (Mac only)
python fix_ssl.py
```

---

## ▶️ Running the App

### Streamlit Version
```bash
streamlit run streamlit_app.py
# Opens at http://localhost:8501
```

### Flask Version
```bash
python flask_app/app.py
# Opens at http://localhost:5000
```

---

## 🧪 Testing & Debugging

```bash
# Test PDF text extraction
python modules/parser.py path/to/resume.pdf

# Test NLP scorer
python modules/scorer.py

# Full diagnosis report (debug low scores)
python diagnose.py path/to/resume.pdf
```

---

## 📡 Deployment

### Streamlit Cloud (Free)
1. Push to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect repo → set main file: `streamlit_app.py`
4. Deploy

### Render (Flask — Free)
1. Push to GitHub
2. Go to [render.com](https://render.com) → New Web Service
3. Connect repo
4. Build command: `pip install -r requirements.txt`
5. Start command: `python flask_app/app.py`
6. Deploy

---

## 🔬 How Scoring Works

| Method | Weight | Description |
|--------|--------|-------------|
| Keyword Match | 50% | % of JD keywords found in resume |
| TF-IDF Cosine | 30% | Vector space similarity |
| Bigram Phrases | 20% | Multi-word phrase matching |

**Score interpretation:**
| Score | Label | Meaning |
|-------|-------|---------|
| 75–100% | 🟢 Excellent Match | Strong candidate |
| 50–75%  | 🔵 Good Match | Worth interviewing |
| 25–50%  | 🟡 Partial Match | Some relevant skills |
| 0–25%   | 🔴 Low Match | Significant skill gap |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.9+ |
| NLP | scikit-learn (TF-IDF, cosine similarity) |
| PDF Parsing | pdfplumber + PyPDF2 |
| DOCX Parsing | python-docx |
| Data | pandas |
| UI (v1) | Streamlit |
| UI (v2) | Flask + HTML/CSS/JS |
| Deployment | Streamlit Cloud / Render |

---

## 📝 Resume Description

> Built an NLP-based AI Resume Screening System with dual interfaces
> (Streamlit + Flask). Extracts text from PDF/DOCX resumes, computes
> similarity scores using TF-IDF cosine similarity, keyword matching,
> and bigram phrase analysis. Deployed on Streamlit Cloud and Render.

---

## 🔮 Future Improvements

- [ ] BERT/sentence-transformer semantic embeddings
- [ ] Skill gap analysis (missing keywords highlighted)
- [ ] Named entity recognition for skills extraction
- [ ] Batch processing with async workers (Celery + Redis)
- [ ] User authentication and history dashboard
- [ ] OCR support for scanned PDF resumes

---

## 👤 Author

**Ansar Kamal**
- Email: ansarkamal9@gmail.com
- LinkedIn: [your-linkedin]
- GitHub: [your-github]

---

*Built with ❤️ using Python, scikit-learn, Streamlit & Flask*
