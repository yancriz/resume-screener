# streamlit_app.py
# ─────────────────────────────────────────────────────────────────
# STREAMLIT INTERFACE — AI Resume Screener with AI Feedback
# Run with: streamlit run streamlit_app.py
# ─────────────────────────────────────────────────────────────────

import os
import sys
import tempfile
import streamlit as st
import pandas as pd

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.parser import extract_text
from modules.scorer import screen_resumes
import config

# ── Ensure uploads folder exists ──────────────────────────────
os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)


# ══════════════════════════════════════════════════════════════
# PAGE CONFIG — Must be FIRST Streamlit command
# ══════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="AI Resume Screener",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ══════════════════════════════════════════════════════════════
# CUSTOM CSS
# ══════════════════════════════════════════════════════════════

st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1f1f1f;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        font-size: 1rem;
        color: #666;
        margin-bottom: 1rem;
    }
    .feedback-box {
        padding: 10px 14px;
        border-radius: 8px;
        margin-bottom: 8px;
        font-size: 13px;
        line-height: 1.5;
    }
    .strength-box   { background: #d4edda; color: #155724; }
    .gap-box        { background: #f8d7da; color: #721c24; }
    .suggestion-box { background: #cce5ff; color: #004085; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# HELPER: Process a single uploaded file
# ══════════════════════════════════════════════════════════════

def process_uploaded_file(uploaded_file) -> dict:
    """
    Saves uploaded file to temp location, extracts text,
    then deletes the temp file.

    Returns:
        dict with 'name' + 'text'  on success
        dict with 'name' + 'error' on failure
    """
    ext = os.path.splitext(uploaded_file.name)[1].lower()

    if ext not in ['.pdf', '.docx']:
        return {'name': uploaded_file.name,
                'error': f"Unsupported type: {ext}. Use PDF or DOCX."}

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            tmp.write(uploaded_file.getvalue())
            tmp_path = tmp.name

        text = extract_text(tmp_path)
        name = uploaded_file.name.replace(ext, '').strip()
        return {'name': name or uploaded_file.name, 'text': text}

    except Exception as e:
        return {'name': uploaded_file.name, 'error': str(e)}

    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except Exception:
                pass


# ══════════════════════════════════════════════════════════════
# HELPER: Style results dataframe
# ══════════════════════════════════════════════════════════════

def style_results_df(df: pd.DataFrame):
    """Applies green/blue/yellow/red color-coding to results table."""

    def color_percentage(val):
        try:
            score = float(str(val).replace('%', '')) / 100
            if score >= 0.75:
                return 'background-color:#d4edda;color:#155724;font-weight:500'
            elif score >= 0.50:
                return 'background-color:#cce5ff;color:#004085;font-weight:500'
            elif score >= 0.25:
                return 'background-color:#fff3cd;color:#856404;font-weight:500'
            else:
                return 'background-color:#f8d7da;color:#721c24;font-weight:500'
        except Exception:
            return ''

    def color_match_level(val):
        colors = {
            'Excellent Match': 'background-color:#d4edda;color:#155724;font-weight:500',
            'Good Match':      'background-color:#cce5ff;color:#004085;font-weight:500',
            'Partial Match':   'background-color:#fff3cd;color:#856404;font-weight:500',
            'Low Match':       'background-color:#f8d7da;color:#721c24;font-weight:500',
        }
        return colors.get(val, '')

    return (
        df.style
        .map(color_percentage,  subset=['Percentage'])
        .map(color_match_level, subset=['Match Level'])
        .set_properties(**{'font-size': '14px', 'text-align': 'left'})
    )


# ══════════════════════════════════════════════════════════════
# HELPER: Render AI feedback for one candidate
# ══════════════════════════════════════════════════════════════

def render_feedback(candidate_name: str, fb: dict):
    """
    Renders AI feedback cards for one candidate.
    Called once per candidate in the feedback section.
    """
    hire_colors = {
        'Strong Yes': ('🟢', '#d4edda', '#155724'),
        'Yes':        ('✅', '#cce5ff', '#004085'),
        'Maybe':      ('🟡', '#fff3cd', '#856404'),
        'No':         ('🔴', '#f8d7da', '#721c24'),
    }
    signal             = fb.get('hire_signal', 'Maybe')
    emoji, bg, txt     = hire_colors.get(signal, ('⚪', '#f8f9fa', '#333333'))

    with st.expander(
        f"{emoji} {candidate_name}  —  Hire Signal: **{signal}**",
        expanded=True
    ):
        # ── Summary banner ──────────────────────────────────────
        st.info(f"📋 **Summary:** {fb.get('summary', 'No summary available.')}")

        # ── Three columns ───────────────────────────────────────
        c1, c2, c3 = st.columns(3)

        with c1:
            st.markdown("#### ✅ Strengths")
            for item in fb.get('strengths', []):
                st.markdown(
                    f'<div class="feedback-box strength-box">✅ {item}</div>',
                    unsafe_allow_html=True
                )

        with c2:
            st.markdown("#### ❌ Skill Gaps")
            for item in fb.get('gaps', []):
                st.markdown(
                    f'<div class="feedback-box gap-box">❌ {item}</div>',
                    unsafe_allow_html=True
                )

        with c3:
            st.markdown("#### 💡 Suggestions")
            for item in fb.get('suggestions', []):
                st.markdown(
                    f'<div class="feedback-box suggestion-box">💡 {item}</div>',
                    unsafe_allow_html=True
                )


# ══════════════════════════════════════════════════════════════
# MAIN APP
# ══════════════════════════════════════════════════════════════

def main():

    # ── Header ─────────────────────────────────────────────────
    st.markdown('<p class="main-title">🤖 AI Resume Screener</p>',
                unsafe_allow_html=True)
    st.markdown(
        '<p class="subtitle">Screen and rank resumes using NLP '
        '— TF-IDF · Keyword Match · Bigram Phrases · AI Feedback</p>',
        unsafe_allow_html=True
    )
    st.divider()


    # ══════════════════════════════════════════════════════════
    # SIDEBAR
    # ══════════════════════════════════════════════════════════

    with st.sidebar:

        # ── Job Description ─────────────────────────────────────
        st.markdown("### 📋 Job Description")
        st.markdown("Paste the complete job description below:")

        job_description = st.text_area(
            label="Job Description",
            placeholder=(
                "Example:\n"
                "We are looking for a Python Developer with experience "
                "in Flask, REST APIs, machine learning, SQL databases, "
                "and cloud deployment..."
            ),
            height=300,
            label_visibility="collapsed"
        )

        if job_description:
            wc = len(job_description.split())
            st.caption(f"📝 {wc} words · {len(job_description)} characters")

        st.divider()

        # ── Settings ────────────────────────────────────────────
        with st.expander("⚙️ Settings"):
            min_score_pct = st.slider(
                "Minimum match score to display (%)",
                min_value=0, max_value=50,
                value=0, step=5,
                help="Resumes below this score are hidden from results"
            )
            show_keywords = st.checkbox("Show matched keywords", value=True)
            show_debug    = st.checkbox("Show extracted text (debug)", value=False)

        st.divider()

        # ── AI Status indicator ─────────────────────────────────
        st.markdown("### 🤖 AI Feedback Status")
        try:
            from modules.ai_features import is_ai_available
            if is_ai_available():
                st.success("✅ Groq AI connected")
                st.caption(f"Model: {config.GROQ_MODEL}")
            else:
                st.warning(
                    "⚠️ AI not configured\n\n"
                    "Add `GROQ_API_KEY` to `.env`\n\n"
                    "[Get free key →](https://console.groq.com)"
                )
        except ImportError:
            st.warning("⚠️ ai_features module not found")


    # ══════════════════════════════════════════════════════════
    # MAIN AREA — File Upload
    # ══════════════════════════════════════════════════════════

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("📄 Upload Resumes")
        uploaded_files = st.file_uploader(
            label="Upload resume files",
            type=['pdf', 'docx'],
            accept_multiple_files=True,
            help=f"Upload up to {config.MAX_RESUMES} PDF or DOCX files.",
            label_visibility="collapsed"
        )

    with col2:
        st.subheader("📊 Status")
        if uploaded_files:
            st.metric("Resumes uploaded", len(uploaded_files))
            for f in uploaded_files:
                size_kb = len(f.getvalue()) // 1024
                st.caption(f"📎 {f.name} ({size_kb} KB)")
        else:
            st.info("No files uploaded yet")

    # ── Validation messages ─────────────────────────────────────
    st.divider()

    can_screen = bool(uploaded_files) and bool(job_description.strip())

    if not uploaded_files:
        st.warning("⬆️ Please upload at least one resume to begin.")
    elif not job_description.strip():
        st.warning("⬅️ Please enter a job description in the sidebar.")

    screen_btn = st.button(
        "🔍 Screen Resumes",
        type="primary",
        disabled=not can_screen,
        use_container_width=True
    )


    # ══════════════════════════════════════════════════════════
    # PROCESSING — Runs when Screen button is clicked
    # ══════════════════════════════════════════════════════════

    if screen_btn and can_screen:

        # Clear any previous AI feedback from session state
        # so old results don't show after a new screening
        if 'feedback'    in st.session_state: del st.session_state['feedback']
        if 'resume_data' in st.session_state: del st.session_state['resume_data']
        if 'results_df'  in st.session_state: del st.session_state['results_df']

        # ── STEP 1: Parse files ─────────────────────────────────
        resume_data = []
        errors      = []
        total       = len(uploaded_files)
        progress    = st.progress(0, text="Starting...")

        for i, f in enumerate(uploaded_files):
            progress.progress(
                (i + 1) / total,
                text=f"Parsing {f.name} ... ({i+1}/{total})"
            )
            result = process_uploaded_file(f)

            # Show raw extracted text if debug mode is on
            if show_debug and 'text' in result:
                with st.expander(f"🔍 Extracted text: {f.name}"):
                    st.text(result['text'][:800])

            if 'error' in result:
                errors.append(f"❌ {result['name']}: {result['error']}")
            else:
                resume_data.append(result)

        progress.empty()

        # Show file errors if any
        if errors:
            with st.expander(f"⚠️ {len(errors)} file(s) had errors",
                             expanded=True):
                for e in errors:
                    st.error(e)

        # ── STEP 2: NLP Scoring ─────────────────────────────────
        if resume_data:
            with st.spinner("🧠 Analysing resumes with NLP..."):
                try:
                    results_df = screen_resumes(resume_data, job_description)

                    # Apply minimum score filter from settings
                    if min_score_pct > 0:
                        results_df = results_df[
                            results_df['Score'] >= min_score_pct / 100
                        ]

                    # Remove keywords column if user toggled off
                    if not show_keywords and 'Matched Keywords' in results_df.columns:
                        results_df = results_df.drop(columns=['Matched Keywords'])

                except Exception as e:
                    st.error(f"❌ Scoring failed: {str(e)}")
                    st.stop()

            # Save to session state so AI feedback can access later
            st.session_state['resume_data']    = resume_data
            st.session_state['results_df']     = results_df
            st.session_state['job_description'] = job_description

        else:
            st.error("❌ No resumes could be processed. Please check your files.")
            st.stop()

    # ══════════════════════════════════════════════════════════
    # RESULTS — Show whenever results exist in session state
    # ══════════════════════════════════════════════════════════

    if 'results_df' in st.session_state:

        results_df      = st.session_state['results_df']
        resume_data     = st.session_state['resume_data']
        job_description = st.session_state.get('job_description', job_description)

        # ── Success banner ──────────────────────────────────────
        st.success(f"✅ Done! {len(results_df)} resume(s) ranked successfully.")

        # ── Summary metrics ─────────────────────────────────────
        if len(results_df) > 0:
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("🥇 Top Match",
                      results_df.iloc[0]['Percentage'])
            m2.metric("📈 Average Score",
                      f"{results_df['Score'].mean()*100:.1f}%")
            m3.metric("⭐ Excellent Matches",
                      len(results_df[results_df['Match Level'] == 'Excellent Match']))
            m4.metric("📄 Total Screened",
                      len(results_df))
            st.divider()

        # ── Results table ───────────────────────────────────────
        st.subheader("📊 Screening Results")
        st.dataframe(
            style_results_df(results_df),
            use_container_width=True,
            height=min(450, 80 + len(results_df) * 45)
        )

        # ── Download CSV ────────────────────────────────────────
        st.download_button(
            label="⬇️ Download Results as CSV",
            data=results_df.to_csv(index=False),
            file_name="screening_results.csv",
            mime="text/csv",
            use_container_width=True
        )

        # ── Top Candidate Spotlight ─────────────────────────────
        if len(results_df) > 0:
            st.divider()
            st.subheader("🏆 Top Candidate Spotlight")

            top = results_df.iloc[0]
            sc1, sc2 = st.columns(2)

            with sc1:
                st.markdown(f"**👤 Candidate:**   {top['Candidate']}")
                st.markdown(f"**📊 Score:**       {top['Percentage']}")
                st.markdown(f"**🏷️ Match Level:** {top['Match Level']}")

            with sc2:
                if show_keywords and 'Matched Keywords' in top.index:
                    kws = top['Matched Keywords']
                    st.markdown("**🔑 Matched Keywords:**")
                    if kws and kws != 'None found':
                        pills = ' '.join([
                            f'<span style="background:#e3f2fd;color:#1565c0;'
                            f'padding:3px 10px;border-radius:12px;margin:2px;'
                            f'display:inline-block;font-size:13px">{k}</span>'
                            for k in kws.split(', ')[:10]
                        ])
                        st.markdown(pills, unsafe_allow_html=True)


        # ══════════════════════════════════════════════════════
        # AI FEEDBACK SECTION
        # ══════════════════════════════════════════════════════

        st.divider()
        st.subheader("🤖 AI Resume Feedback")
        st.markdown(
            "Get detailed AI analysis of each resume — "
            "strengths, skill gaps, and specific improvement suggestions."
        )

        try:
            from modules.ai_features import (
                is_ai_available,
                get_resume_feedback,
                get_batch_feedback
            )

            if not is_ai_available():
                # ── No API key — show setup guide ───────────────
                st.warning(
                    "🔑 **AI Feedback is not configured.**\n\n"
                    "**To enable it (free, 2 minutes):**\n"
                    "1. Go to [console.groq.com](https://console.groq.com) "
                    "and sign up with Google\n"
                    "2. Click **API Keys** → **Create API Key**\n"
                    "3. Add this line to your `.env` file:\n"
                    "   ```\n   GROQ_API_KEY=gsk_your_key_here\n   ```\n"
                    "4. Restart the app with `streamlit run streamlit_app.py`"
                )

            else:
                # ── AI is available — show controls ─────────────
                ai_col1, ai_col2 = st.columns([2, 1])

                with ai_col1:
                    feedback_mode = st.radio(
                        "Generate feedback for:",
                        options=["🥇 Top candidate only",
                                 "👥 All candidates"],
                        horizontal=True,
                        help="All candidates uses more API calls and takes longer"
                    )

                with ai_col2:
                    st.markdown("")   # spacer
                    generate_btn = st.button(
                        "🧠 Generate AI Feedback",
                        type="primary",
                        use_container_width=True
                    )

                # ── Generate feedback when button clicked ────────
                if generate_btn:

                    if "Top candidate" in feedback_mode:
                        # Single candidate — top scorer
                        top_name  = results_df.iloc[0]['Candidate']
                        top_score = float(results_df.iloc[0]['Score'])

                        # Find resume text for top candidate
                        top_text = next(
                            (r['text'] for r in resume_data
                             if r['name'] == top_name),
                            ""
                        )

                        if not top_text:
                            st.error(
                                f"Could not find resume text for {top_name}. "
                                "Please re-upload and screen again."
                            )
                        else:
                            with st.spinner(
                                f"🤖 AI is analysing {top_name}'s resume..."
                            ):
                                feedback = get_resume_feedback(
                                    resume_text=top_text,
                                    job_description=job_description,
                                    score=top_score,
                                    candidate_name=top_name
                                )
                            # Store in session state
                            st.session_state['feedback'] = {top_name: feedback}
                            st.success("✅ AI feedback generated!")

                    else:
                        # All candidates
                        candidate_count = len(resume_data)
                        with st.spinner(
                            f"🤖 AI is analysing all {candidate_count} "
                            f"resume(s)... this takes a moment"
                        ):
                            all_feedback = get_batch_feedback(
                                resume_data=resume_data,
                                job_description=job_description,
                                results_df=results_df
                            )
                        st.session_state['feedback'] = all_feedback
                        st.success(
                            f"✅ AI feedback generated for "
                            f"{candidate_count} candidate(s)!"
                        )

                # ── Display feedback if it exists ────────────────
                if ('feedback' in st.session_state and
                        st.session_state['feedback']):

                    st.markdown("---")
                    st.markdown("### 📋 Feedback Results")

                    # Sort feedback by results ranking
                    # so candidates appear in rank order
                    ranked_names = results_df['Candidate'].tolist()
                    feedback_dict = st.session_state['feedback']

                    sorted_feedback = {
                        name: feedback_dict[name]
                        for name in ranked_names
                        if name in feedback_dict
                    }

                    for candidate_name, fb in sorted_feedback.items():
                        render_feedback(candidate_name, fb)

                    # ── Download feedback as text ────────────────
                    feedback_text = ""
                    for name, fb in sorted_feedback.items():
                        feedback_text += f"\n{'='*50}\n"
                        feedback_text += f"CANDIDATE: {name}\n"
                        feedback_text += f"HIRE SIGNAL: {fb.get('hire_signal','')}\n"
                        feedback_text += f"\nSUMMARY:\n{fb.get('summary','')}\n"
                        feedback_text += f"\nSTRENGTHS:\n"
                        for s in fb.get('strengths', []):
                            feedback_text += f"  + {s}\n"
                        feedback_text += f"\nGAPS:\n"
                        for g in fb.get('gaps', []):
                            feedback_text += f"  - {g}\n"
                        feedback_text += f"\nSUGGESTIONS:\n"
                        for s in fb.get('suggestions', []):
                            feedback_text += f"  * {s}\n"

                    st.download_button(
                        label="⬇️ Download AI Feedback as TXT",
                        data=feedback_text,
                        file_name="ai_feedback.txt",
                        mime="text/plain",
                        use_container_width=True
                    )

        except ImportError:
            st.error(
                "❌ `modules/ai_features.py` not found. "
                "Make sure you created this file."
            )
        except Exception as e:
            st.error(f"❌ AI module error: {str(e)}")


    # ══════════════════════════════════════════════════════════
    # HOW IT WORKS — Always visible at bottom
    # ══════════════════════════════════════════════════════════

    with st.expander("ℹ️ How does the scoring work?"):
        st.markdown("""
        This tool uses a **weighted combination of 3 NLP methods**:

        | Method | Weight | What it measures |
        |---|---|---|
        | **Keyword Match** | 50% | % of JD keywords found in resume |
        | **TF-IDF Cosine** | 30% | Overall topic similarity |
        | **Bigram Phrases** | 20% | Multi-word skill matching |

        **Score interpretation:**
        - 🟢 **75–100%** → Excellent Match — strong candidate
        - 🔵 **50–75%**  → Good Match — worth interviewing
        - 🟡 **25–50%**  → Partial Match — some relevant skills
        - 🔴 **0–25%**   → Low Match — significant skill gap

        > **Note:** Scores of 50–75% are real-world strong matches.
        > 100% would mean the resume is an exact copy of the JD.

        **AI Feedback** uses Groq's LLaMA3 model to provide:
        - Specific strengths from the resume
        - Skill gaps vs the job description
        - Actionable improvement suggestions
        - A hire signal recommendation
        """)

    # ── Footer ──────────────────────────────────────────────────
    st.divider()
    st.caption(
        "🤖 AI Resume Screener · Python · Streamlit · scikit-learn · Groq LLaMA3 · "
        "TF-IDF + Keyword Match + Bigram Phrase Scoring + AI Feedback"
    )


if __name__ == '__main__':
    main()