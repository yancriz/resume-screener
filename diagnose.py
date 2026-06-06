# diagnose.py
# ─────────────────────────────────────────────────────────────
# DIAGNOSTIC SCRIPT — Run this to debug low scores
# Usage: python diagnose.py path/to/resume.pdf
# ─────────────────────────────────────────────────────────────

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.parser import extract_text
from modules.scorer import (
    clean_text,
    keyword_match_score,
    tfidf_score,
    bigram_phrase_score,
    compute_similarity
)

print("=" * 60)
print("FULL DIAGNOSIS REPORT")
print("=" * 60)

# ── PDF PATH ───────────────────────────────────────────────────
pdf_path = sys.argv[1] if len(sys.argv) > 1 else "CV_Ansar.pdf"

# ── SAMPLE JD for testing ──────────────────────────────────────
test_jd = """
We are looking for a Python Developer and Data Science enthusiast
with hands-on experience in Python programming and automation.
Required Skills: Python, API integration, HTML, CSS, SQL,
speech recognition, text-to-speech, data science, AI,
automation, problem solving, communication, Excel,
numerical simulations, scientific computing, mathematical modeling.
"""

# ── STEP 1: Extraction ─────────────────────────────────────────
print(f"\n📄 STEP 1: PDF TEXT EXTRACTION  ({pdf_path})")
print("-" * 40)
try:
    raw_text = extract_text(pdf_path)
    print(f"✅ Extracted {len(raw_text)} characters, {len(raw_text.split())} words")
    print(f"\n   Preview (first 300 chars):")
    print(f"   {repr(raw_text[:300])}")
except Exception as e:
    print(f"❌ Extraction failed: {e}")
    sys.exit(1)

# ── STEP 2: Cleaning ───────────────────────────────────────────
print(f"\n\n🧹 STEP 2: TEXT CLEANING")
print("-" * 40)
cleaned_resume = clean_text(raw_text)
cleaned_jd     = clean_text(test_jd)
print(f"   Resume: {len(raw_text.split())} words → {len(cleaned_resume.split())} words after cleaning")
print(f"   JD    : {len(test_jd.split())} words → {len(cleaned_jd.split())} words after cleaning")
print(f"\n   Cleaned resume (first 300 chars):")
print(f"   {cleaned_resume[:300]}")

# ── STEP 3: Keyword overlap ────────────────────────────────────
print(f"\n\n🔑 STEP 3: KEYWORD MATCHING")
print("-" * 40)
resume_words = set(cleaned_resume.split())
jd_words     = set(cleaned_jd.split())
common       = resume_words.intersection(jd_words)
print(f"   Resume unique words : {len(resume_words)}")
print(f"   JD unique words     : {len(jd_words)}")
print(f"   Common words        : {len(common)}")
print(f"\n   Matching words: {sorted(common)}")

# ── STEP 4: Score breakdown ────────────────────────────────────
print(f"\n\n📊 STEP 4: DETAILED SCORE BREAKDOWN")
print("-" * 40)
kw, matched = keyword_match_score(raw_text, test_jd)
tf          = tfidf_score(raw_text, test_jd)
bg          = bigram_phrase_score(raw_text, test_jd)
final       = compute_similarity(raw_text, test_jd)

print(f"   Keyword Match Score  : {kw*100:.1f}%   (weight 50%)")
print(f"   TF-IDF Cosine Score  : {tf*100:.1f}%   (weight 30%)")
print(f"   Bigram Phrase Score  : {bg*100:.1f}%   (weight 20%)")
print(f"   {'─'*35}")
print(f"   FINAL WEIGHTED SCORE : {final*100:.1f}%")
print(f"\n   Top matched keywords : {matched[:10]}")

print("\n" + "=" * 60)
print("END OF DIAGNOSIS")
print("=" * 60)
