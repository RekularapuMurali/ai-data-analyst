import streamlit as st
import textwrap
from pathlib import Path
from analyst import load_data, suggest_prompts, prompt_to_code, run_code, ask_llm

# ── PAGE CONFIG ─────────────────────────────────────
st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── LOAD CSS ────────────────────────────────────────
def load_css(filepath: str = "styles.css"):
    p = Path(__file__).parent / filepath
    try:
        text = p.read_text(encoding="utf-8")
        st.markdown(f"<style>{text}</style>", unsafe_allow_html=True)
    except Exception:
        st.warning("Could not load styles.css; using default Streamlit styles.")

load_css()

# ── HEADER ──────────────────────────────────────────
st.markdown("""
<div class="app-header">
    <div class="app-header-icon">📊</div>
    <div class="app-header-text">
        <div class="app-header-title">AI Data Analyst</div>
        <div class="app-header-subtitle">Intelligent · Explainable · Fast Analytics</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── SIDEBAR ─────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-brand">AI Data Analyst</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-tagline">Enterprise Analytics</div>', unsafe_allow_html=True)

    use_llm = st.checkbox("Use Local LLM", value=False)
    llm_model = st.text_input("LLM Model", value="llama3.1")

    st.markdown("---")
    st.markdown('<div class="sidebar-section-label">Workflow</div>', unsafe_allow_html=True)
    st.markdown("""
    <ol class="sidebar-steps">
        <li>Upload dataset</li>
        <li>Pick suggested analysis</li>
        <li>Run analysis</li>
    </ol>
    """, unsafe_allow_html=True)

# ── FILE UPLOAD ─────────────────────────────────────
st.markdown('<div class="section-title">📁 Upload Dataset</div>', unsafe_allow_html=True)
st.markdown('<div class="section-subtitle">Drop in a CSV, Excel, or JSON file to start exploring — analysis and previews generate automatically.</div>', unsafe_allow_html=True)

ucol, _ = st.columns([3, 1])
with ucol:
    uploaded = st.file_uploader("Drag or click to upload (CSV, XLSX, JSON)", type=["csv", "xls", "xlsx", "json"], label_visibility="visible")

if uploaded is None:
    st.info("Upload a dataset to begin — supports CSV, Excel and JSON files.")
    st.stop()

# Reset any "selected suggestion" left over from a previous dataset, since
# suggested prompts reference column names that may not exist in the new file.
if st.session_state.get('uploaded_name') != uploaded.name:
    st.session_state['uploaded_name'] = uploaded.name
    st.session_state.pop('selected_prompt', None)

# ── LOAD DATA ───────────────────────────────────────
try:
    df = load_data(uploaded)
except Exception as e:
    st.error(f"Failed to load file: {e}")
    st.stop()

# ── METRICS ─────────────────────────────────────────
if 'df' in locals():
    rows, cols, missing, numeric = st.columns(4)

    with rows:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{len(df):,}</div>
            <div class="metric-label">Rows</div>
        </div>
        """, unsafe_allow_html=True)

    with cols:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{len(df.columns)}</div>
            <div class="metric-label">Columns</div>
        </div>
        """, unsafe_allow_html=True)

    with missing:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{df.isnull().sum().sum():,}</div>
            <div class="metric-label">Missing Values</div>
        </div>
        """, unsafe_allow_html=True)

    with numeric:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">
                {len(df.select_dtypes(include='number').columns)}
            </div>
            <div class="metric-label">Numeric Columns</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── DATA PREVIEW ────────────────────────────────────
    with st.expander("🔍 Dataset Preview", expanded=False):
        st.dataframe(df.head(100), use_container_width=True)

    # ── ANALYSIS SECTION ────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">🧠 Analysis</div>', unsafe_allow_html=True)

    suggestions = suggest_prompts(df)

    left, right = st.columns([3, 1])

    with left:

        def _clear_selected_prompt():
            st.session_state.pop('selected_prompt', None)

        selected = st.selectbox(
            "Suggested Analysis",
            suggestions,
            on_change=_clear_selected_prompt,
        )

        custom = st.text_area(
            "Custom Query",
            height=120,
            placeholder="Example: Calculate monthly revenue growth trend...",
            on_change=_clear_selected_prompt,
        )

    with right:

        st.markdown("""
        <div class="result-box">
            <div class="panel-heading">💡 Suggested Prompts</div>
        """, unsafe_allow_html=True)

        # render suggestions as clickable buttons
        for i, s in enumerate(suggestions[:8], 1):
            key = f"suggest_{i}"
            if st.button(f"{i}. {s}", key=key):
                st.session_state['selected_prompt'] = s

    final_prompt = st.session_state.get('selected_prompt') or (custom.strip() if custom.strip() else selected)

    st.markdown(textwrap.dedent(f"""
    <div class="result-box result-box--accent">
        <div class="eyebrow-label">🔍 Active Query</div>
        <div class="active-query-text">{final_prompt}</div>
    </div>
    """), unsafe_allow_html=True)

    run_clicked = st.button("Run Analysis")

    # ── EXECUTE ─────────────────────────────────────────
    if run_clicked:

        with st.spinner("Running AI analysis..."):

            code = prompt_to_code(final_prompt, df)

            if code:
                res = run_code(df, code)

            else:

                if use_llm:

                    system = (
                        "You are a helpful data analyst and will respond with Python code only.\n"
                        "You must return code inside a ```python ... ``` block.\n"
                        "The DataFrame is named df.\n"
                    )

                    raw = system + "\n# User prompt: " + final_prompt

                    llm_out = ask_llm(raw, model=llm_model)

                    if "```python" in llm_out:

                        code = llm_out.split("```python")[1].split("```")[0]

                        res = run_code(df, code)

                    else:
                        st.error("LLM did not return executable Python.")
                        st.stop()

                else:
                    st.warning(
                        "Enable local LLM for advanced free-form custom analysis."
                    )
                    st.stop()

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">📈 Results</div>', unsafe_allow_html=True)

        if res["type"] == "text":
            out = res.get("output", "")
            # basic sanitize: strip HTML tags to avoid raw HTML rendering
            import re
            clean = re.sub(r"<[^>]+>", "", out)
            # render as markdown (code fences if multi-line)
            if "\n" in clean:
                st.markdown("**Result**")
                st.markdown(f"```{clean}```")
            else:
                st.markdown("**Result**")
                st.markdown(clean)

        elif res["type"] == "dataframe":

            st.dataframe(res["df"], use_container_width=True)

            csv = res["df"].to_csv(index=False).encode("utf-8")

            col1, col2, col3 = st.columns([1, 1, 2])
            
            with col1:
                st.download_button(
                    "⬇ Download CSV",
                    data=csv,
                    file_name="analysis.csv",
                    mime="text/csv",
                    use_container_width=True
                )

        elif res["type"] == "image":

            st.image(res["path"], use_container_width=True)

        else:
            st.markdown('<div class="result-box">', unsafe_allow_html=True)
            st.write(res)
            st.markdown('</div>', unsafe_allow_html=True)