"""Prompt Doctor"""

import streamlit as st
from levels import get_domains, get_domain_icon, get_domain_description, get_level, get_max_level
from runner import run_prompt
from examiner import grade_prompt

st.set_page_config(page_title="Prompt Doctor", page_icon="⚕️", layout="wide", initial_sidebar_state="collapsed")

DEFAULT = {
    "current_level": 1, "unlocked_level": 1, "student_prompt": "",
    "verdict": None, "live_output": None, "last_run_level": 0,
    "domain": "Customer Support", "submitting": False, "show_modal": False,
}
for k, v in DEFAULT.items():
    if k not in st.session_state:
        st.session_state[k] = v

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html, body, .stApp { background: #0a0a0f !important; font-family: 'Inter', sans-serif !important; }
.stApp > header, #MainMenu, .stDeployButton,
div[data-testid="stToolbar"], div[data-testid="stDecoration"] { display: none !important; }
.block-container { padding: 0 0 60px 0 !important; max-width: 100% !important; }

/* ── Hero ── */
.hero {
    text-align: center; padding: 44px 24px 28px;
    background: #111118; border-bottom: 1px solid #1e1e2e;
}
.hero-brand { display: inline-flex; align-items: center; gap: 16px; margin-bottom: 14px; }
.hero-icon {
    width: 60px; height: 60px; border-radius: 16px;
    background: linear-gradient(135deg, #6366f1, #4f46e5);
    display: flex; align-items: center; justify-content: center;
    font-size: 30px; box-shadow: 0 4px 24px rgba(99,102,241,0.4); flex-shrink: 0;
}
.hero h1 { font-size: 54px; font-weight: 800; color: #f1f5f9; letter-spacing: -0.04em; line-height: 1; }
.hero h1 span { color: #818cf8; }
.hero p { font-size: 16px; color: #64748b; max-width: 500px; margin: 0 auto; line-height: 1.65; }

/* ── Steps Bar ── */
.steps-bar {
    background: #111118; border-bottom: 1px solid #1e1e2e;
    padding: 0 40px; display: flex; align-items: stretch; height: 72px;
}
.step-item {
    display: flex; align-items: center; gap: 12px; flex: 1; padding: 0 16px;
    position: relative; border-bottom: 3px solid transparent; transition: border-color 0.2s;
}
.step-item.active { border-bottom-color: #6366f1; }
.step-item.done   { border-bottom-color: #10b981; }
.step-item:not(:last-child)::after {
    content: ''; position: absolute; right: 0; top: 50%;
    transform: translateY(-50%); width: 1px; height: 32px; background: #1e1e2e;
}
.step-num {
    width: 32px; height: 32px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 13px; font-weight: 700; flex-shrink: 0;
}
.step-num.done   { background: #10b981; color: #fff; }
.step-num.active { background: #6366f1; color: #fff; box-shadow: 0 0 0 4px rgba(99,102,241,0.2); }
.step-num.locked { background: #1e1e2e; color: #475569; border: 1.5px solid #2d2d3d; }
.step-text .stitle { font-size: 14px; font-weight: 600; }
.step-text .stitle.done   { color: #10b981; }
.step-text .stitle.active { color: #818cf8; }
.step-text .stitle.locked { color: #475569; }
.step-text .ssub { font-size: 11px; color: #334155; margin-top: 2px; }

/* ── Page body ── */
.page-body { max-width: 1200px; margin: 0 auto; padding: 28px 32px; }

/* ── Card ── */
.card { background: #111118; border: 1px solid #1e1e2e; border-radius: 12px; padding: 20px 24px; margin-bottom: 18px; }
.card-label { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.1em; color: #6366f1; margin-bottom: 14px; }

/* ── Selectbox ── */
div[data-testid="stSelectbox"] > div > div {
    border-radius: 8px !important; border: 1.5px solid #1e1e2e !important;
    background: #1a1a24 !important; color: #e2e8f0 !important; font-size: 15px !important;
}
div[data-testid="stSelectbox"] label { display: none !important; }

/* ── Textarea ── */
div[data-testid="stTextArea"] textarea {
    border-radius: 10px !important; border: 1.5px solid #1e1e2e !important;
    background: #0d0d14 !important; color: #e2e8f0 !important;
    font-size: 15px !important; line-height: 1.7 !important;
    padding: 16px 18px !important; font-family: 'Inter', sans-serif !important;
    caret-color: #818cf8 !important;
}
div[data-testid="stTextArea"] textarea:focus {
    border-color: #6366f1 !important; box-shadow: 0 0 0 3px rgba(99,102,241,0.15) !important;
}
div[data-testid="stTextArea"] textarea::placeholder { color: #334155 !important; font-style: italic !important; }
div[data-testid="stTextArea"] label { display: none !important; }

/* ── Buttons ── */
div.stButton > button {
    border-radius: 8px !important; font-weight: 600 !important;
    font-size: 15px !important; padding: 10px 22px !important;
    transition: all 0.15s ease !important; border: none !important;
}
div.stButton > button[kind="primary"] {
    background: #6366f1 !important; color: #fff !important; box-shadow: 0 2px 12px rgba(99,102,241,0.35) !important;
}
div.stButton > button[kind="primary"]:hover:not(:disabled) {
    background: #4f46e5 !important; box-shadow: 0 4px 20px rgba(99,102,241,0.5) !important;
}
div.stButton > button[kind="primary"]:disabled { opacity: 0.35 !important; }
div.stButton > button:not([kind]) {
    background: #1a1a24 !important; color: #94a3b8 !important; border: 1.5px solid #1e1e2e !important;
}
div.stButton > button:not([kind]):hover { background: #1e1e2e !important; color: #e2e8f0 !important; }

/* ── Expander ── */
div[data-testid="stExpander"] {
    border: 1.5px solid #1e1e2e !important; border-radius: 10px !important;
    background: #111118 !important; margin: 0 0 12px 0 !important; overflow: hidden !important;
}
div[data-testid="stExpander"] summary { font-size: 14px !important; font-weight: 600 !important; color: #94a3b8 !important; padding: 14px 18px !important; }
div[data-testid="stExpander"] summary:hover { color: #818cf8 !important; }

/* ── Sample box ── */
.sample-box {
    background: #0d0d14; border-radius: 8px; padding: 14px 16px;
    font-size: 14px; color: #94a3b8; line-height: 1.65;
    white-space: pre-wrap; word-break: break-word; border: 1px solid #1e1e2e;
}

/* ── Principle rows ── */
.p-row { display: flex; align-items: flex-start; gap: 12px; padding: 12px 0; border-bottom: 1px solid #1a1a24; }
.p-row:last-child { border-bottom: none; }
.p-icon { font-size: 16px; flex-shrink: 0; margin-top: 1px; }
.p-name { font-size: 14px; font-weight: 600; }
.p-name.pass    { color: #10b981; }
.p-name.fail    { color: #f87171; }
.p-name.neutral { color: #e2e8f0; }
.p-desc { font-size: 13px; color: #475569; margin-top: 3px; line-height: 1.5; }
.p-weak { font-size: 13px; color: #fbbf24; background: rgba(251,191,36,0.08); border: 1px solid rgba(251,191,36,0.2); border-radius: 6px; padding: 7px 12px; margin-top: 8px; }
.p-hint { font-size: 13px; color: #818cf8; background: rgba(99,102,241,0.08); border: 1px solid rgba(99,102,241,0.2); border-radius: 6px; padding: 7px 12px; margin-top: 5px; }

/* ── Verdict ── */
.verdict-pass   { background: rgba(16,185,129,0.08); border: 1.5px solid rgba(16,185,129,0.25); border-radius: 10px; padding: 18px 22px; margin-bottom: 18px; text-align: center; }
.verdict-revise { background: rgba(248,113,113,0.08); border: 1.5px solid rgba(248,113,113,0.25); border-radius: 10px; padding: 18px 22px; margin-bottom: 18px; text-align: center; }
.verdict-pass h3   { color: #10b981; font-size: 18px; font-weight: 700; }
.verdict-revise h3 { color: #f87171; font-size: 18px; font-weight: 700; }
.verdict-pass p, .verdict-revise p { color: #64748b; font-size: 14px; margin-top: 4px; }

/* ── Output ── */
.out-panel {
    background: #050508; border: 1px solid #1e1e2e; border-radius: 10px; padding: 16px 18px;
    font-family: 'JetBrains Mono', monospace; font-size: 13px; line-height: 1.7;
    white-space: pre-wrap; color: #94a3b8; max-height: 340px; overflow-y: auto; word-break: break-word;
}

/* ── Empty state ── */
.empty-state { display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 340px; text-align: center; gap: 12px; }
.empty-state .ei { font-size: 52px; opacity: 0.3; }
.empty-state h3  { font-size: 19px; font-weight: 700; color: #e2e8f0; }
.empty-state p   { font-size: 14px; color: #475569; max-width: 300px; line-height: 1.6; }

/* ── Level badge ── */
.lvl-tag { display: inline-flex; align-items: center; gap: 6px; background: rgba(99,102,241,0.15); color: #818cf8; font-size: 12px; font-weight: 600; padding: 4px 12px; border-radius: 20px; margin-bottom: 10px; border: 1px solid rgba(99,102,241,0.2); }

::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-thumb { background: #1e1e2e; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ── HERO ──
st.markdown("""
<div class="hero">
    <div class="hero-brand">
        <div class="hero-icon">⚕️</div>
        <h1><span>Prompt</span> Doctor</h1>
    </div>
    <p>Master prompt engineering through 5 progressive levels.<br>Write better prompts. Get graded by AI. Level up.</p>
</div>
""", unsafe_allow_html=True)

# ── STEPS BAR ──
LEVEL_NAMES = {1: "Basic", 2: "Structured", 3: "Few-shot", 4: "Reasoning", 5: "Robust"}
LEVEL_SUBS  = {1: "Role + instruction", 2: "JSON output", 3: "Examples", 4: "Chain-of-thought", 5: "Adversarial defense"}

steps_html = '<div class="steps-bar">'
for i in range(1, 6):
    if i < st.session_state.current_level:
        cls, num_cls, icon = "done", "done", "✓"
    elif i == st.session_state.current_level:
        cls, num_cls, icon = "active", "active", str(i)
    else:
        cls, num_cls, icon = "", "locked", str(i)
    steps_html += f"""<div class="step-item {cls}">
        <div class="step-num {num_cls}">{icon}</div>
        <div class="step-text">
            <div class="stitle {num_cls}">{LEVEL_NAMES[i]}</div>
            <div class="ssub">{LEVEL_SUBS[i]}</div>
        </div>
    </div>"""
steps_html += '</div>'
st.markdown(steps_html, unsafe_allow_html=True)

# ── LEVEL COMPLETE PAGE (replaces layout when modal should show) ──
if st.session_state.show_modal:
    lvl = st.session_state.current_level
    lvl_name = LEVEL_NAMES.get(lvl, "")
    is_last = lvl >= get_max_level()
    next_lvl = lvl + 1

    st.markdown(f"""
    <div style="display:flex;align-items:center;justify-content:center;min-height:60vh;padding:40px 20px;">
        <div style="background:#111118;border:1px solid #1e1e2e;border-radius:20px;padding:52px 56px;
                    text-align:center;max-width:500px;width:100%;
                    box-shadow:0 8px 40px rgba(0,0,0,0.5);">
            <div style="font-size:64px;margin-bottom:16px;">🎉</div>
            <div style="font-size:28px;font-weight:800;color:#f1f5f9;margin-bottom:10px;">
                Level {lvl} Completed Successfully!
            </div>
            <div style="font-size:15px;color:#64748b;line-height:1.65;margin-bottom:32px;">
                You mastered the <strong style="color:#818cf8;">{lvl_name}</strong> technique.<br>
                {"Ready to take on Level " + str(next_lvl) + "?" if not is_last else "You've conquered all 5 levels — outstanding!"}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    _, mc, _ = st.columns([2, 2, 2])
    with mc:
        btn_label = f"Enter Level {next_lvl} →" if not is_last else "🏆 Start Over"
        if st.button(btn_label, type="primary", use_container_width=True, key="modal_btn"):
            if not is_last:
                st.session_state.current_level = next_lvl
                st.session_state.unlocked_level = max(st.session_state.unlocked_level, next_lvl)
            else:
                for k, val in DEFAULT.items():
                    st.session_state[k] = val
            st.session_state.verdict = None
            st.session_state.live_output = None
            st.session_state.last_run_level = 0
            st.session_state.student_prompt = ""
            st.session_state.submitting = False
            st.session_state.show_modal = False
            st.balloons()
            st.rerun()
    st.stop()

# ── DATA ──
current_data = get_level(st.session_state.domain, st.session_state.current_level)

# ── LAYOUT ──
st.markdown('<div class="page-body">', unsafe_allow_html=True)
left, right = st.columns([5, 6], gap="large")

# ════════ LEFT ════════
with left:
    # Domain
    st.markdown('<div class="card"><div class="card-label">Select Domain</div>', unsafe_allow_html=True)
    domains = get_domains()
    domain_labels = [f"{get_domain_icon(d)}  {d}" for d in domains]
    idx = domains.index(st.session_state.domain) if st.session_state.domain in domains else 0
    chosen = st.selectbox("domain", domain_labels, index=idx, key="domain_select", label_visibility="collapsed")
    st.session_state.domain = chosen.split("  ", 1)[1] if "  " in chosen else chosen
    st.markdown(f'<p style="font-size:13px;color:#64748b;margin-top:8px;">{get_domain_description(st.session_state.domain)}</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Task
    st.markdown(f"""<div class="card">
        <div class="card-label">Current Task</div>
        <div class="lvl-tag">{current_data.get('icon','📋')} Level {current_data['level']} · {current_data['name']}</div>
        <p style="font-size:14px;color:#64748b;line-height:1.65;margin-bottom:10px;">{current_data['description']}</p>
        <p style="font-size:14px;color:#cbd5e1;line-height:1.65;"><strong style="color:#818cf8;">Your task:</strong> {current_data['task']}</p>
    </div>""", unsafe_allow_html=True)

    # Sample Input
    with st.expander("📥 Sample Input", expanded=False):
        st.markdown(f'<div class="sample-box">{current_data["sample_input"]}</div>', unsafe_allow_html=True)

    # Principles
    with st.expander("📋 Principles Checked", expanded=False):
        for p in current_data["principles"]:
            st.markdown(f"""<div class="p-row">
                <span class="p-icon">○</span>
                <div><div class="p-name neutral">{p['name']}</div>
                <div class="p-desc">{p['description']}</div></div>
            </div>""", unsafe_allow_html=True)

    # Prompt editor
    st.markdown('<div class="card"><div class="card-label">✏️ Write Your Prompt</div>', unsafe_allow_html=True)
    prompt_val = st.text_area(
        "prompt", value=st.session_state.student_prompt,
        placeholder="e.g. You are a customer support agent. Your task is to...\nBe concise and professional.",
        height=220, key="prompt_input", label_visibility="collapsed"
    )
    st.session_state.student_prompt = prompt_val
    c1, c2 = st.columns([3, 1])
    with c1:
        if st.button("🩺  Submit for Examination", type="primary", use_container_width=True,
                     disabled=not bool(prompt_val.strip()) or st.session_state.submitting):
            st.session_state.submitting = True
            st.rerun()
    with c2:
        if st.button("Clear", use_container_width=True):
            st.session_state.student_prompt = ""
            st.session_state.verdict = None
            st.session_state.live_output = None
            st.session_state.submitting = False
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# ════════ RIGHT ════════
with right:
    if st.session_state.submitting and st.session_state.student_prompt.strip():
        with st.spinner("Running your prompt against the sample input..."):
            live = run_prompt(st.session_state.student_prompt, current_data["sample_input"])
            st.session_state.live_output = live
        with st.spinner("Examiner is grading your prompt..."):
            v = grade_prompt(
                st.session_state.domain, st.session_state.current_level,
                st.session_state.student_prompt, current_data["sample_input"], live,
            )
            st.session_state.verdict = v
            st.session_state.last_run_level = st.session_state.current_level
            st.session_state.submitting = False
            if v.get("verdict") == "pass":
                st.session_state.show_modal = True
            st.rerun()

    if st.session_state.verdict is not None and st.session_state.last_run_level == st.session_state.current_level:
        v = st.session_state.verdict
        is_pass = v.get("verdict") == "pass"

        if is_pass:
            st.markdown('<div class="verdict-pass"><h3>✅ Passed!</h3><p>Your prompt meets all required principles.</p></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="verdict-revise"><h3>🔄 Needs Revision</h3><p>Some principles need attention — review the checklist below.</p></div>', unsafe_allow_html=True)

        # Checklist
        st.markdown('<div class="card" style="margin-bottom:18px;"><div class="card-label">Principles Checklist</div>', unsafe_allow_html=True)
        for p in v.get("principles", []):
            p_pass = p.get("pass", False)
            weak = p.get("weakness", "")
            hint = p.get("question", "")
            st.markdown(f"""<div class="p-row">
                <span class="p-icon">{"✅" if p_pass else "❌"}</span>
                <div style="flex:1;">
                    <div class="p-name {"pass" if p_pass else "fail"}">{p.get('name','?')}</div>
                    {"<div class='p-weak'>⚠️ " + weak + "</div>" if not p_pass and weak else ""}
                    {"<div class='p-hint'>💡 " + hint + "</div>" if not p_pass and hint else ""}
                </div>
            </div>""", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        if "_error" in v:
            st.error(f"Examiner error: {v['_error']}")

        # Output
        st.markdown('<div class="card"><div class="card-label">🖥 Live Model Output</div>', unsafe_allow_html=True)
        if st.session_state.live_output:
            if str(st.session_state.live_output).startswith("ERROR"):
                st.error(st.session_state.live_output)
            else:
                st.markdown(f'<div class="out-panel">{st.session_state.live_output}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    elif not st.session_state.submitting:
        st.markdown(f"""<div class="card empty-state">
            <div class="ei">{get_domain_icon(st.session_state.domain)}</div>
            <h3>Ready when you are</h3>
            <p>Write your prompt on the left and click <strong>Submit for Examination</strong> to get graded.</p>
        </div>""", unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)
