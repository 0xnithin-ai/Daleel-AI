# app/streamlit_app.py

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv()

import streamlit as st


def _render_sidebar_logo() -> None:
    """
    Show logo from local assets first, then fallback to text.
    This avoids broken logo issues from external URLs.
    """
    project_root = Path(__file__).resolve().parent.parent
    candidate_logos = [
        project_root / "assets" / "logo.png",
        project_root / "assets" / "daleel-logo.png",
        project_root / "assets" / "logo.jpg",
    ]

    for logo_path in candidate_logos:
        if logo_path.exists():
            st.image(str(logo_path), use_container_width=True)
            return

    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #f953c6 0%, #b91d73 100%);
            color: white;
            border-radius: 12px;
            padding: 10px 12px;
            text-align: center;
            font-weight: 700;
            letter-spacing: 0.2px;
            margin-bottom: 4px;
        ">
            🌸 Daleel
        </div>
        """,
        unsafe_allow_html=True,
    )

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Daleel AI Shopping Advisor",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.hero {
    background: linear-gradient(135deg, #f953c6 0%, #b91d73 100%);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    color: white;
    margin-bottom: 1.5rem;
}
.hero h1 { margin: 0; font-size: 2rem; font-weight: 700; }
.hero p  { margin: 0.5rem 0 0; opacity: 0.9; font-size: 1rem; }
.subhead {
    background: #fff8fd;
    border: 1px solid #f5d6ea;
    border-radius: 12px;
    padding: 0.8rem 1rem;
    margin-bottom: 1rem;
    color: #3a2140;
    font-weight: 500;
}

.card {
    background: white;
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    border-left: 4px solid #f953c6;
}
.card.essential   { border-left-color: #e53935; }
.card.recommended { border-left-color: #fb8c00; }
.card.nice_to_have { border-left-color: #43a047; }

.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-right: 6px;
}
.badge-essential    { background: #ffebee; color: #c62828; }
.badge-recommended  { background: #fff3e0; color: #e65100; }
.badge-nice_to_have { background: #e8f5e9; color: #2e7d32; }
.badge-found        { background: #e3f2fd; color: #1565c0; }
.badge-not-found    { background: #f5f5f5; color: #616161; }

.price-tag {
    font-size: 1.1rem;
    font-weight: 700;
    color: #b91d73;
}
.why-ar {
    direction: rtl;
    text-align: right;
    background: #fdf4fb;
    border-radius: 8px;
    padding: 0.6rem 0.9rem;
    margin-top: 0.5rem;
    font-size: 0.9rem;
    color: #555;
}
.out-of-scope {
    background: #fff8e1;
    border: 1px solid #ffe082;
    border-radius: 12px;
    padding: 1.5rem;
    text-align: center;
}
.confidence-bar {
    height: 4px;
    border-radius: 4px;
    background: #f0f0f0;
    margin-top: 8px;
}
.confidence-fill {
    height: 4px;
    border-radius: 4px;
    background: linear-gradient(90deg, #f953c6, #b91d73);
}
.empty-state {
    border: 1px dashed #d7d7d7;
    border-radius: 12px;
    padding: 1rem;
    color: #666;
    background: #fafafa;
}
</style>
""", unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    _render_sidebar_logo()
    st.markdown("---")
    st.markdown("### ⚙️ Settings")
    add_arabic = st.toggle("Generate Arabic copy", value=True)
    show_raw = st.toggle("Show raw JSON output", value=False)
    st.markdown("---")
    st.markdown("**Example queries:**")
    examples = [
        "My baby is 6 months old and we're starting solids next week.",
        "I'm 36 weeks pregnant with my first baby.",
        "Going back to work in 2 weeks, baby is 3 months.",
        "طفلي عمره 9 أشهر وبدأ يحبو. شو أحتاج؟",
        "Gift for a friend who just had a baby. Budget 150 AED.",
        "I have twins, both are 4 months old. One has reflux.",
    ]
    for ex in examples:
        if st.button(ex[:50] + ("…" if len(ex) > 50 else ""), key=f"ex_{ex[:20]}"):
            st.session_state["input_box"] = ex


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>🌸 Daleel AI Shopping Advisor</h1>
  <p>Tell me where you are in your parenting journey — I'll find exactly what you need.</p>
</div>
""", unsafe_allow_html=True)
st.markdown(
    """
    <div class="subhead">
      Smart, stage-aware recommendations grounded in catalog results (no made-up products).
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Input ─────────────────────────────────────────────────────────────────────
if "input_box" not in st.session_state:
    st.session_state["input_box"] = ""

user_input = st.text_area(
    "Your situation (English or Arabic):",
    height=90,
    placeholder="e.g. 'My baby just turned 6 months and we're starting solids next week...'",
    key="input_box",
)

col1, col2 = st.columns([1, 5])
with col1:
    run_btn = st.button("🔍 Get Recommendations", type="primary", use_container_width=True)
with col2:
    if not user_input.strip():
        st.markdown('<div class="empty-state">Tip: add age/stage details for better results (e.g. 6 months, starting solids).</div>', unsafe_allow_html=True)

# ── Run agent ─────────────────────────────────────────────────────────────────
if run_btn and user_input.strip():
    from agent.core import run_agent

    with st.spinner("Thinking… (this may take 10-20 seconds)"):
        try:
            output = run_agent(user_input.strip(), add_arabic=add_arabic)
            result = output["result"]
        except Exception as e:
            st.error(f"Agent error: {e}")
            st.stop()

    # ── Out-of-scope ─────────────────────────────────────────────────────────
    if isinstance(result, dict):
        st.error(f"⚠️ Parse/validation error: {result.get('parse_error', result)}")
        if show_raw:
            st.code(output.get("raw_output", ""), language="text")
        st.stop()

    if not result.in_scope:
        st.markdown(f"""
        <div class="out-of-scope">
          <h3>🚫 Outside Daleel's scope</h3>
          <p>{result.out_of_scope_reason}</p>
          <p style="color:#999; font-size:0.85rem;">Daleel covers products for mothers, babies and children aged 0-12.</p>
        </div>
        """, unsafe_allow_html=True)
        st.stop()

    # ── Header ────────────────────────────────────────────────────────────────
    st.markdown(f"### 👶 {result.detected_stage}")
    meta_col1, meta_col2, meta_col3 = st.columns(3)
    with meta_col1:
        st.metric("Recommendations", len(result.recommendations))
    with meta_col2:
        st.metric("Language Output", "EN + AR" if add_arabic else "EN only")
    with meta_col3:
        avg_conf = (
            sum(r.confidence for r in result.recommendations) / len(result.recommendations)
            if result.recommendations else 0
        )
        st.metric("Avg Confidence", f"{int(avg_conf * 100)}%")

    if result.agent_note_en:
        st.info(f"ℹ️ {result.agent_note_en}")
    if result.agent_note_ar:
        st.markdown(f'<div class="why-ar">ℹ️ {result.agent_note_ar}</div>', unsafe_allow_html=True)

    # ── Recommendation cards ──────────────────────────────────────────────────
    st.markdown(f"**{len(result.recommendations)} recommendation(s)** — sorted by priority")

    priority_order = {"essential": 0, "recommended": 1, "nice_to_have": 2}
    sorted_recs = sorted(
        result.recommendations,
        key=lambda r: priority_order.get(r.priority.value, 99)
    )

    for rec in sorted_recs:
        priority_val = rec.priority.value
        priority_labels = {
            "essential": "🔴 Essential",
            "recommended": "🟠 Recommended",
            "nice_to_have": "🟢 Nice to have",
        }
        catalog_badge = (
            '<span class="badge badge-found">✓ In catalog</span>'
            if rec.found_in_catalog
            else '<span class="badge badge-not-found">⚠ Not found in catalog</span>'
        )
        price_html = f'<span class="price-tag">AED {rec.price_aed:,.0f}</span>' if rec.price_aed else ""
        conf_pct = int(rec.confidence * 100)

        product_line = (
            f"<strong>{rec.product_name}</strong> by {rec.brand}"
            if rec.product_name
            else f"<em>{rec.category} (no specific product found)</em>"
        )

        st.markdown(f"""
        <div class="card {priority_val}">
          <div style="display:flex; justify-content:space-between; align-items:flex-start;">
            <div>
              <span class="badge badge-{priority_val}">{priority_labels[priority_val]}</span>
              {catalog_badge}
              <h4 style="margin:0.5rem 0 0.25rem;">{rec.category}</h4>
              <p style="margin:0; color:#444;">{product_line}</p>
            </div>
            <div style="text-align:right; min-width:80px;">
              {price_html}
              <div style="font-size:0.75rem; color:#999; margin-top:4px;">Confidence: {conf_pct}%</div>
              <div class="confidence-bar">
                <div class="confidence-fill" style="width:{conf_pct}%;"></div>
              </div>
            </div>
          </div>
          <p style="margin:0.75rem 0 0; color:#555;">{rec.why_now_en}</p>
          {"<div class='why-ar'>" + rec.why_now_ar + "</div>" if rec.why_now_ar else ""}
        </div>
        """, unsafe_allow_html=True)

    # ── Raw JSON ──────────────────────────────────────────────────────────────
    if show_raw:
        st.markdown("---")
        st.markdown("**Raw structured output:**")
        st.json(json.loads(result.model_dump_json()))
