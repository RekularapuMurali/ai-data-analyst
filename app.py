import streamlit as st
from analyst import load_data, suggest_prompts, prompt_to_code, run_code, ask_llm

# ── PAGE CONFIG ─────────────────────────────────────
st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── LOAD CSS ────────────────────────────────────────
def load_css(filepath):
    with open(filepath) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css("styles.css")

# ── HEADER ──────────────────────────────────────────
st.markdown("""
<div style="margin-bottom:3rem; padding: 2rem 0;">
    <div class="main-title">AI Data Analyst</div>
    <div class="subtitle">
        💡 Intelligent • 📊 Explainable • ⚡ Fast Analytics
    </div>
</div>
""", unsafe_allow_html=True)

# ── SIDEBAR ─────────────────────────────────────────
with st.sidebar:

    st.markdown("""
    <div style="text-align:center; padding:1.5rem 0 2.5rem 0; border-bottom: 1px solid rgba(255,255,255,0.15); margin-bottom: 2rem;">
        <div style="font-size:3.5rem; margin-bottom:0.5rem;">📊</div>

        <div style="
            font-size:1.4rem;
            font-weight:700;
            margin-top:0.5rem;
            color: #ffffff;
            letter-spacing: -0.5px;
        ">
            AI Analyst
        </div>

        <div style="
            font-size:0.8rem;
            opacity:0.8;
            letter-spacing:0.12em;
            text-transform:uppercase;
            margin-top: 0.5rem;
            font-weight: 600;
        ">
            🤖 Claude / Ollama Powered
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div style="color: rgba(255,255,255,0.85); font-weight: 700; font-size: 1rem; margin-bottom: 1rem; letter-spacing: 0.5px;">⚙️ Settings</div>', unsafe_allow_html=True)

    use_llm = st.checkbox(
        "Use Local LLM",
        value=False
    )

    llm_model = st.text_input(
        "LLM Model",
        value="llama3.1",
        placeholder="e.g., llama3.1, mistral"
    )

    st.markdown('<div style="margin: 2rem 0; padding: 1px 0; border-top: 1px solid rgba(255,255,255,0.15);"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="margin-top: 1.5rem;">
        <div style="
            color: rgba(255,255,255,0.85);
            font-weight: 700;
            font-size: 0.95rem;
            margin-bottom: 1rem;
            letter-spacing: 0.5px;
            text-transform: uppercase;
        ">📘 Workflow</div>

        <div style="
            color: rgba(255,255,255,0.75);
            font-size: 0.9rem;
            line-height: 1.8;
        ">
        <div style="margin-bottom: 0.5rem;">1️⃣ Upload your dataset</div>
        <div style="margin-bottom: 0.5rem;">2️⃣ Select suggested analysis</div>
        <div style="margin-bottom: 0.5rem;">3️⃣ Or ask your own question</div>
        <div>4️⃣ Run AI analysis instantly</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── FILE UPLOAD ─────────────────────────────────────
st.markdown('<div class="section-title">📁 Upload Dataset</div>', unsafe_allow_html=True)

uploaded = st.file_uploader(
    "Upload CSV, Excel, or JSON",
    type=["csv", "xls", "xlsx", "json"],
    label_visibility="collapsed"
)

if uploaded is None:

    st.markdown("""
    <div class="result-box" style="text-align:center; padding:3rem;">
        <div style="font-size:4rem;">�</div>

        <div style="
            font-size:1.3rem;
            font-weight:700;
            margin-top:1rem;
            color:#0B1F3A;
        ">
            Upload a dataset to begin
        </div>

        <div style="
            color:#6B7280;
            margin-top:0.5rem;
        ">
            Supports CSV, Excel and JSON files
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.stop()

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

        selected = st.selectbox(
            "Suggested Analysis",
            suggestions
        )

        custom = st.text_area(
            "Custom Query",
            height=120,
            placeholder="Example: Calculate monthly revenue growth trend..."
        )

    with right:

        st.markdown("""
        <div class="result-box">
            <div style="
                font-weight:700;
                margin-bottom:1.2rem;
                color:#0B1F3A;
                font-size: 1rem;
                letter-spacing: -0.3px;
            ">
                💡 Suggested Prompts
            </div>
        """, unsafe_allow_html=True)

        for i, s in enumerate(suggestions[:4], 1):
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #f8fafd 0%, #f0f4fa 100%);
                border-radius:12px;
                padding:0.9rem;
                margin-bottom:0.8rem;
                font-size:0.85rem;
                border:1px solid #e5eaf2;
                line-height: 1.5;
                color: #0B1F3A;
                transition: all 0.3s ease;
            "
            onmouseover="this.style.background='linear-gradient(135deg, #f0f4fa 0%, #e8ecf5 100%)'; this.style.borderColor='#2c5aa0'; this.style.boxShadow='0 4px 12px rgba(44, 90, 160, 0.1)';"
            onmouseout="this.style.background='linear-gradient(135deg, #f8fafd 0%, #f0f4fa 100%)'; this.style.borderColor='#e5eaf2'; this.style.boxShadow='none';"
            >
                <span style="color: #2c5aa0; font-weight: 700;">{i}.</span> {s[:70]}{"..." if len(s) > 70 else ""}
            </div>
            """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    final_prompt = custom.strip() if custom.strip() else selected

    st.markdown(f"""
    <div class="result-box" style="margin-top:1.5rem; border-left: 4px solid #2c5aa0;">
        <div style="
            font-size:0.8rem;
            color:#5a6b85;
            letter-spacing:0.1em;
            text-transform:uppercase;
            font-weight: 700;
        ">
            🔍 Active Query
        </div>

        <div style="
            margin-top:0.8rem;
            font-weight:600;
            color:#0B1F3A;
            line-height: 1.6;
        ">
            {final_prompt}
        </div>
    </div>
    """, unsafe_allow_html=True)

    run_clicked = st.button("▶ Run Analysis", use_container_width=True)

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

                else:
                    st.warning(
                        "Enable local LLM for advanced free-form custom analysis."
                    )
                    st.stop()

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">📈 Results</div>', unsafe_allow_html=True)

        if res["type"] == "text":

            st.markdown("""
            <div class="result-box">
                <div style="padding: 1rem; border-radius: 8px; background: #f8fafd;">
                    <pre style="margin: 0; color: #0B1F3A; white-space: pre-wrap; word-wrap: break-word; font-size: 0.9rem;">""", unsafe_allow_html=True)
            
            st.text(res["output"])
            
            st.markdown("""
                    </pre>
                </div>
            </div>
            """, unsafe_allow_html=True)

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