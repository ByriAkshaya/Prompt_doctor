"""
Prompt Doctor — Premium AI Prompt Grader
Glassmorphism UI · Animated Background · Progressive Levels · Domain-Specific Challenges
"""

import streamlit as st
from levels import get_domains, get_domain_icon, get_domain_description, get_level, get_max_level
from runner import run_prompt
from examiner import grade_prompt

# ── Page config ──────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Prompt Doctor — Master Prompt Engineering",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Session state ────────────────────────────────────────────────────────
DEFAULT = {
    "current_level": 1,
    "unlocked_level": 1,
    "student_prompt": "",
    "verdict": None,
    "live_output": None,
    "last_run_level": 0,
    "domain": "Customer Support",
    "show_success_modal": False,
    "modal_level": 1,
    "submitting": False,
}

for key, val in DEFAULT.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ═══════════════════════════════════════════════════════════════════════════
# INJECTED CSS
# ═══════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;700&display=swap');

/* ── Reset & Base ── */
* { font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important; box-sizing: border-box; }
html, body, .stApp {
    background: #0a0a1a !important;
    min-height: 100vh;
}
.stApp > header { display: none !important; }
#MainMenu, .stDeployButton, div[data-testid="stToolbar"], div[data-testid="stDecoration"] { display: none !important; }

/* ── Animated Background ── */
.bg-container {
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    overflow: hidden;
    z-index: 0;
    pointer-events: none;
}
.bg-blob {
    position: absolute;
    border-radius: 50%;
    filter: blur(80px);
    opacity: 0.15;
    animation: blobFloat 20s ease-in-out infinite;
}
.bg-blob:nth-child(1) {
    width: 600px; height: 600px;
    background: radial-gradient(circle, #6366f1, #4f46e5);
    top: -200px; left: -100px;
    animation-delay: 0s;
}
.bg-blob:nth-child(2) {
    width: 500px; height: 500px;
    background: radial-gradient(circle, #8b5cf6, #7c3aed);
    bottom: -150px; right: -100px;
    animation-delay: -7s;
}
.bg-blob:nth-child(3) {
    width: 400px; height: 400px;
    background: radial-gradient(circle, #06b6d4, #0891b2);
    top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    animation-delay: -14s;
}
.bg-grid {
    position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    background-image:
        linear-gradient(rgba(99,102,241,0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(99,102,241,0.03) 1px, transparent 1px);
    background-size: 60px 60px;
}
@keyframes blobFloat {
    0%, 100% { transform: translate(0, 0) scale(1); }
    25% { transform: translate(50px, -30px) scale(1.05); }
    50% { transform: translate(-20px, 40px) scale(0.95); }
    75% { transform: translate(30px, -20px) scale(1.02); }
}

/* ── Content wrapper ── */
.content-wrapper {
    position: relative;
    z-index: 1;
    max-width: 1400px;
    margin: 0 auto;
    padding: 16px 24px 40px;
}

/* ── Hero Section ── */
.hero {
    text-align: center;
    padding: 32px 0 24px;
}
.hero-logo {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 80px;
    height: 80px;
    background: linear-gradient(135deg, rgba(99,102,241,0.15), rgba(139,92,246,0.10));
    border: 1px solid rgba(99,102,241,0.20);
    border-radius: 24px;
    margin-bottom: 12px;
    font-size: 40px;
    backdrop-filter: blur(10px);
    transition: transform 0.3s ease;
    animation: logoPulse 3s ease-in-out infinite;
}
@keyframes logoPulse {
    0%, 100% { box-shadow: 0 0 20px rgba(99,102,241,0.10); }
    50% { box-shadow: 0 0 40px rgba(99,102,241,0.25); }
}
.hero h1 {
    font-size: 48px;
    font-weight: 800;
    letter-spacing: -0.03em;
    background: linear-gradient(135deg, #e0e7ff, #a5b4fc, #818cf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0 0 8px 0;
    line-height: 1.2;
}
.hero p {
    font-size: 18px;
    color: #94a3b8;
    margin: 0;
    font-weight: 400;
    max-width: 600px;
    margin: 0 auto;
}
.hero p strong {
    color: #818cf8;
    font-weight: 600;
}

/* ── Glass Card ── */
.glass {
    background: rgba(255,255,255,0.04) !important;
    backdrop-filter: blur(20px) !important;
    -webkit-backdrop-filter: blur(20px) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 20px !important;
    padding: 24px 28px !important;
    margin-bottom: 20px !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 8px 32px rgba(0,0,0,0.20) !important;
}
.glass:hover {
    border-color: rgba(99,102,241,0.20) !important;
    box-shadow: 0 12px 40px rgba(99,102,241,0.10) !important;
}

/* ── Section label ── */
.section-label {
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: #6366f1;
    margin-bottom: 12px;
}

/* ── Progress Stepper ── */
.stepper {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    padding: 8px 4px 0;
    margin-bottom: 4px;
}
.step {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    flex: 1;
    position: relative;
    min-width: 0;
}
.step-dot {
    width: 42px;
    height: 42px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 14px;
    position: relative;
    z-index: 2;
    transition: all 0.5s cubic-bezier(0.34, 1.56, 0.64, 1);
    cursor: default;
    border: 2px solid transparent;
}
.step-dot.passed {
    background: linear-gradient(135deg, #10b981, #059669);
    color: white;
    box-shadow: 0 4px 16px rgba(16,185,129,0.35);
    border-color: rgba(16,185,129,0.3);
}
.step-dot.current {
    background: linear-gradient(135deg, #6366f1, #4f46e5);
    color: white;
    box-shadow: 0 4px 20px rgba(99,102,241,0.45);
    transform: scale(1.12);
    border-color: rgba(99,102,241,0.4);
    animation: stepPulse 2s ease-in-out infinite;
}
@keyframes stepPulse {
    0%, 100% { box-shadow: 0 4px 20px rgba(99,102,241,0.45); }
    50% { box-shadow: 0 4px 30px rgba(99,102,241,0.65); }
}
.step-dot.locked {
    background: rgba(255,255,255,0.05);
    color: rgba(255,255,255,0.2);
    border-color: rgba(255,255,255,0.06);
}
.step-dot.locked::after {
    content: '\01F512';
    font-size: 12px;
    line-height: 1;
}
.step-dot.passed::after { content: '\2713'; font-size: 16px; }
.step-label {
    font-size: 10px;
    font-weight: 500;
    text-align: center;
    color: rgba(255,255,255,0.30);
    letter-spacing: 0.02em;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 100%;
    padding: 0 2px;
}
.step-label.passed { color: #34d399; font-weight: 600; }
.step-label.current { color: #a5b4fc; font-weight: 600; }
/* Connector */
.step-line {
    position: absolute;
    top: 21px;
    left: calc(50% + 24px);
    width: calc(100% - 48px);
    height: 2px;
    background: rgba(255,255,255,0.06);
    z-index: 1;
    border-radius: 1px;
}
.step-line.done {
    background: linear-gradient(90deg, #10b981, #059669);
    box-shadow: 0 0 8px rgba(16,185,129,0.20);
}

/* ── Domain select ── */
div[data-testid="stSelectbox"] > div > div {
    border-radius: 14px !important;
    border: 1px solid rgba(99,102,241,0.15) !important;
    background: rgba(255,255,255,0.04) !important;
    backdrop-filter: blur(10px) !important;
    color: white !important;
    padding: 2px 8px !important;
}
div[data-testid="stSelectbox"] label {
    color: #6366f1 !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}

/* ── Text area ── */
div[data-testid="stTextArea"] textarea {
    border-radius: 14px !important;
    border: 1px solid rgba(99,102,241,0.12) !important;
    background: rgba(10, 10, 26, 0.95) !important;
    color: #e2e8f0 !important;
    font-size: 14px !important;
    line-height: 1.7 !important;
    padding: 16px 18px !important;
    transition: all 0.2s ease !important;
    caret-color: #6366f1 !important;
}
div[data-testid="stTextArea"] textarea:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.10) !important;
}
div[data-testid="stTextArea"] textarea::placeholder {
    color: rgba(255,255,255,0.35) !important;
}
/* Fix browser autofill making background white and text invisible */
div[data-testid="stTextArea"] textarea:-webkit-autofill,
div[data-testid="stTextArea"] textarea:-webkit-autofill:hover,
div[data-testid="stTextArea"] textarea:-webkit-autofill:focus,
div[data-testid="stTextArea"] textarea:-webkit-autofill:active {
    -webkit-text-fill-color: #e2e8f0 !important;
    -webkit-box-shadow: 0 0 0px 1000px rgba(10, 10, 26, 1) inset !important;
    background-color: transparent !important;
    caret-color: #6366f1 !important;
}

/* ── Buttons ── */
div.stButton > button {
    border-radius: 14px !important;
    font-weight: 600 !important;
    font-size: 15px !important;
    padding: 10px 24px !important;
    transition: all 0.25s ease !important;
    border: none !important;
    cursor: pointer !important;
}
div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6366f1, #4f46e5) !important;
    color: white !important;
    box-shadow: 0 4px 16px rgba(99,102,241,0.30) !important;
}
div.stButton > button[kind="primary"]:hover:not(:disabled) {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(99,102,241,0.45) !important;
}
div.stButton > button[kind="primary"]:active:not(:disabled) {
    transform: translateY(0) !important;
}
div.stButton > button[kind="primary"]:disabled {
    opacity: 0.35 !important;
    cursor: not-allowed !important;
}
div.stButton > button:not([kind]) {
    background: rgba(255,255,255,0.04) !important;
    color: #94a3b8 !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
}
div.stButton > button:not([kind]):hover {
    background: rgba(255,255,255,0.08) !important;
    border-color: rgba(99,102,241,0.30) !important;
    color: #e2e8f0 !important;
}

/* ── Verdict cards ── */
.verdict-box {
    border-radius: 16px !important;
    padding: 20px 24px !important;
    text-align: center;
    margin-bottom: 16px;
    transition: all 0.3s ease;
}
.verdict-box.pass {
    background: linear-gradient(135deg, rgba(16,185,129,0.12), rgba(5,150,105,0.05)) !important;
    border: 1px solid rgba(16,185,129,0.20) !important;
}
.verdict-box.revise {
    background: linear-gradient(135deg, rgba(239,68,68,0.10), rgba(220,38,38,0.05)) !important;
    border: 1px solid rgba(239,68,68,0.15) !important;
}
.verdict-box h2 {
    font-size: 22px;
    font-weight: 700;
    margin: 0 0 4px 0;
}
.verdict-box.pass h2 { color: #34d399; }
.verdict-box.revise h2 { color: #f87171; }
.verdict-box p {
    font-size: 14px;
    margin: 0;
    color: #94a3b8;
}

/* ── Principle cards ── */
.principle-item {
    border-radius: 12px;
    padding: 14px 18px;
    margin: 6px 0;
    transition: all 0.2s ease;
}
.principle-item.pass {
    background: rgba(16,185,129,0.06) !important;
    border-left: 3px solid #10b981 !important;
}
.principle-item.fail {
    background: rgba(239,68,68,0.06) !important;
    border-left: 3px solid #ef4444 !important;
}
.weakness-card {
    background: rgba(251,146,60,0.06) !important;
    border: 1px solid rgba(251,146,60,0.12) !important;
    border-radius: 10px !important;
    padding: 10px 14px !important;
    margin: 8px 0 4px 12px !important;
    font-size: 13px !important;
    color: #fdba74 !important;
}
.weakness-card code {
    background: rgba(251,146,60,0.10) !important;
    color: #fed7aa !important;
    padding: 2px 6px !important;
    border-radius: 4px !important;
    font-size: 13px !important;
    font-family: 'JetBrains Mono', monospace !important;
}
.question-card {
    background: rgba(59,130,246,0.06) !important;
    border: 1px solid rgba(59,130,246,0.12) !important;
    border-radius: 10px !important;
    padding: 10px 14px !important;
    margin: 4px 0 8px 12px !important;
    font-size: 13px !important;
    color: #93c5fd !important;
}
.question-card::before {
    content: '💡 ';
    font-weight: 600;
}

/* ── Output box ── */
.output-panel {
    background: #0c0c1e !important;
    border: 1px solid rgba(99,102,241,0.10) !important;
    border-radius: 14px !important;
    padding: 18px 20px !important;
    font-family: 'JetBrains Mono', 'Fira Code', monospace !important;
    font-size: 13px !important;
    line-height: 1.7 !important;
    white-space: pre-wrap !important;
    overflow-x: auto !important;
    color: #a5b4fc !important;
    max-height: 400px;
    overflow-y: auto;
}

/* ── Level badge ── */
.lvl-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: linear-gradient(135deg, rgba(99,102,241,0.15), rgba(79,70,229,0.10));
    border: 1px solid rgba(99,102,241,0.15);
    color: #a5b4fc;
    font-weight: 600;
    font-size: 12px;
    padding: 4px 14px;
    border-radius: 20px;
    margin-bottom: 10px;
}

/* ── Expander ── */
div[data-testid="stExpander"] {
    border: 1px solid rgba(99,102,241,0.08) !important;
    border-radius: 14px !important;
    background: rgba(255,255,255,0.02) !important;
    margin: 8px 0 !important;
    backdrop-filter: blur(10px) !important;
}
div[data-testid="stExpander"] details summary {
    font-size: 13px !important;
    font-weight: 500 !important;
    padding: 12px 16px 12px 36px !important;
    color: #94a3b8 !important;
    white-space: nowrap !important;
    overflow: hidden !important;
    text-overflow: ellipsis !important;
    display: flex !important;
    align-items: center !important;
    gap: 8px !important;
    min-height: 44px !important;
}
div[data-testid="stExpander"] details summary:hover {
    color: #e2e8f0 !important;
}
div[data-testid="stExpander"] details summary p {
    overflow: hidden !important;
    text-overflow: ellipsis !important;
    white-space: nowrap !important;
    margin: 0 !important;
    display: inline !important;
}
/* Fix expander arrow overlapping with text */
div[data-testid="stExpander"] details summary::before {
    display: none !important;
}
div[data-testid="stExpander"] details > summary > svg {
    flex-shrink: 0 !important;
    margin-right: 4px !important;
}

/* ── Modal ── */
.modal-overlay {
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(0,0,0,0.60);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    z-index: 9999;
    display: flex;
    align-items: center;
    justify-content: center;
    animation: fadeIn 0.3s ease;
    pointer-events: none;
}
@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}
.modal-window {
    pointer-events: auto;
    background: linear-gradient(145deg, rgba(30,30,60,0.95), rgba(15,15,40,0.95));
    backdrop-filter: blur(30px);
    border: 1px solid rgba(99,102,241,0.15);
    border-radius: 28px;
    padding: 40px 44px;
    max-width: 460px;
    width: 92%;
    text-align: center;
    box-shadow: 0 24px 80px rgba(0,0,0,0.50), 0 0 40px rgba(99,102,241,0.05);
    animation: modalUp 0.5s cubic-bezier(0.34, 1.56, 0.64, 1);
    position: relative;
    overflow: hidden;
}
@keyframes modalUp {
    from { opacity: 0; transform: translateY(40px) scale(0.95); }
    to { opacity: 1; transform: translateY(0) scale(1); }
}
.modal-close {
    position: absolute;
    top: 16px;
    right: 20px;
    background: none;
    border: none;
    color: rgba(255,255,255,0.30);
    font-size: 24px;
    cursor: pointer;
    transition: color 0.2s ease;
    padding: 4px 8px;
    line-height: 1;
    border-radius: 8px;
    z-index: 10;
}
.modal-close:hover {
    color: rgba(255,255,255,0.70);
    background: rgba(255,255,255,0.05);
}
.modal-icon {
    font-size: 64px;
    margin-bottom: 8px;
    display: block;
}
.modal-title {
    font-size: 26px;
    font-weight: 800;
    background: linear-gradient(135deg, #34d399, #10b981);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 8px 0 6px;
}
.modal-desc {
    font-size: 15px;
    color: #94a3b8;
    margin: 0 0 24px;
    line-height: 1.6;
}

/* ── Confetti in modal ── */
.confetti-wrap {
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 100%;
    pointer-events: none;
    overflow: hidden;
}
.confetti-piece {
    position: absolute;
    width: 8px;
    height: 8px;
    border-radius: 2px;
    top: -10px;
    animation: confettiDrop 2.5s ease-in forwards;
}
.confetti-piece:nth-child(1) { left: 10%; background: #6366f1; animation-delay: 0s; }
.confetti-piece:nth-child(2) { left: 22%; background: #10b981; animation-delay: 0.12s; width: 6px; height: 6px; }
.confetti-piece:nth-child(3) { left: 35%; background: #f59e0b; animation-delay: 0.28s; width: 10px; height: 10px; }
.confetti-piece:nth-child(4) { left: 48%; background: #ef4444; animation-delay: 0.08s; }
.confetti-piece:nth-child(5) { left: 60%; background: #8b5cf6; animation-delay: 0.22s; width: 7px; height: 7px; }
.confetti-piece:nth-child(6) { left: 72%; background: #ec4899; animation-delay: 0.05s; }
.confetti-piece:nth-child(7) { left: 85%; background: #06b6d4; animation-delay: 0.32s; width: 9px; height: 9px; }
.confetti-piece:nth-child(8) { left: 15%; background: #f97316; animation-delay: 0.18s; width: 11px; height: 11px; }
.confetti-piece:nth-child(9) { left: 78%; background: #6366f1; animation-delay: 0.1s; }
.confetti-piece:nth-child(10) { left: 42%; background: #34d399; animation-delay: 0.25s; }
@keyframes confettiDrop {
    0% { transform: translateY(-10px) rotate(0deg); opacity: 1; }
    100% { transform: translateY(520px) rotate(720deg); opacity: 0; }
}

/* ── Empty state ── */
.empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 380px;
    text-align: center;
}
.empty-state span {
    font-size: 72px;
    margin-bottom: 16px;
    opacity: 0.6;
}
.empty-state h3 {
    color: #e2e8f0;
    font-weight: 700;
    margin: 0 0 8px;
    font-size: 20px;
}
.empty-state p {
    color: #64748b;
    font-size: 15px;
    max-width: 320px;
    line-height: 1.6;
    margin: 0;
}

/* ── Spinner ── */
.stSpinner { color: #6366f1 !important; }
.stInfo {
    background: rgba(99,102,241,0.08) !important;
    border: 1px solid rgba(99,102,241,0.12) !important;
    border-radius: 12px !important;
    color: #a5b4fc !important;
}
.stWarning {
    background: rgba(251,146,60,0.08) !important;
    border: 1px solid rgba(251,146,60,0.12) !important;
    border-radius: 12px !important;
    color: #fdba74 !important;
}
.stError {
    background: rgba(239,68,68,0.08) !important;
    border: 1px solid rgba(239,68,68,0.12) !important;
    border-radius: 12px !important;
    color: #fca5a5 !important;
}

/* ── Success message (streamlit) ── */
.stSuccess {
    background: rgba(16,185,129,0.08) !important;
    border: 1px solid rgba(16,185,129,0.12) !important;
    border-radius: 12px !important;
    color: #6ee7b7 !important;
}

/* ── Code in expander ── */
div[data-testid="stExpander"] code, .stCode {
    background: rgba(0,0,0,0.20) !important;
    border-radius: 8px !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(99,102,241,0.20); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(99,102,241,0.35); }

/* ── Responsive ── */
@media (max-width: 992px) {
    .hero h1 { font-size: 32px; }
    .content-wrapper { padding: 12px 16px 32px; }
    .glass { padding: 18px 16px !important; }
    .modal-window { padding: 28px 20px; }
}
@media (max-width: 640px) {
    .hero h1 { font-size: 26px; }
    .step-dot { width: 34px; height: 34px; font-size: 12px; }
    .step-line { top: 17px; left: calc(50% + 20px); width: calc(100% - 40px); }
    .step-label { font-size: 8px; }
    div.stButton > button { font-size: 13px !important; padding: 8px 16px !important; }
}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════
# ANIMATED BACKGROUND
# ═══════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="bg-container">
    <div class="bg-blob"></div>
    <div class="bg-blob"></div>
    <div class="bg-blob"></div>
    <div class="bg-grid"></div>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════
# CONTENT WRAPPER
# ═══════════════════════════════════════════════════════════════════════════
st.markdown("<div class='content-wrapper'>", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════
# HERO
# ═══════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero">
    <div class="hero-logo">✨</div>
    <h1>Prompt Doctor</h1>
    <p>An AI examiner diagnoses your prompt — <strong>you write the cure.</strong><br>
    Master 5 prompt-engineering techniques through real, escalating challenges.</p>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════
# SUCCESS MODAL — removed. Level advancement now happens directly from the
# verdict "Continue to Level" button in the right column.
# ═══════════════════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════════════════
# TWO-COLUMN LAYOUT
# ═══════════════════════════════════════════════════════════════════════════
left_col, right_col = st.columns([1, 1], gap="large")

# ═══════════════════════════════════════════════════════════════════════════
# LEFT COLUMN
# ═══════════════════════════════════════════════════════════════════════════
with left_col:

    # ── Card: Domain + Progress ──
    st.markdown("<div class='glass'>", unsafe_allow_html=True)

    st.markdown("<div class='section-label'>Your Domain</div>", unsafe_allow_html=True)
    domains = get_domains()
    domain_icons = {d: get_domain_icon(d) for d in domains}
    domain_labels = [f"{domain_icons[d]}  {d}" for d in domains]

    selected_idx = domains.index(st.session_state.domain) if st.session_state.domain in domains else 0
    chosen = st.selectbox(
        "Domain",
        domain_labels,
        index=selected_idx,
        key="domain_select",
        label_visibility="collapsed",
    )
    # Extract domain name from label
    st.session_state.domain = chosen.split("  ", 1)[1] if "  " in chosen else chosen

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    st.markdown("<div class='section-label'>Progress</div>", unsafe_allow_html=True)

    # ── Stepper ──
    name_map = {1: "Basic", 2: "Structured", 3: "Few-shot", 4: "Reasoning", 5: "Robust"}
    stepper = '<div class="stepper">'
    for i in range(1, 6):
        completed = i < st.session_state.current_level
        active = i == st.session_state.current_level
        locked = i > st.session_state.unlocked_level

        if completed:
            dot_cls = "passed"
            inner = ""
        elif active:
            dot_cls = "current"
            inner = str(i)
        else:
            dot_cls = "locked"
            inner = ""

        lbl_cls = "passed" if completed else ("current" if active else "")

        stepper += f'<div class="step">'
        if i < 5:
            line_cls = "done" if i < st.session_state.current_level else ""
            stepper += f'<div class="step-line {line_cls}"></div>'
        stepper += f'<div class="step-dot {dot_cls}">{inner}</div>'
        stepper += f'<div class="step-label {lbl_cls}">{name_map[i]}</div>'
        stepper += '</div>'
    stepper += '</div>'
    st.markdown(stepper, unsafe_allow_html=True)

    # Domain description
    st.markdown(
        f'<p style="color:#64748b; font-size:13px; margin:4px 0 0; text-align:center;">'
        f'{get_domain_icon(st.session_state.domain)} {get_domain_description(st.session_state.domain)}</p>',
        unsafe_allow_html=True,
    )

    st.markdown("</div>", unsafe_allow_html=True)

    # ── Card: Level Task ──
    current_data = get_level(st.session_state.domain, st.session_state.current_level)
    st.markdown("<div class='glass'>", unsafe_allow_html=True)

    st.markdown(f"""
    <div class="lvl-badge">
        {current_data.get('icon', '📋')} Level {current_data['level']} · {current_data['name']}
    </div>
    <h2 style="margin:0 0 10px 0; font-weight:700; font-size:20px; color:#e2e8f0;">
        {current_data['name']}
    </h2>
    <p style="color:#94a3b8; font-size:14px; line-height:1.6; margin:0 0 14px 0;">
        {current_data['description']}
    </p>
    <p style="color:#cbd5e1; font-size:14px; line-height:1.6; margin:0 0 4px 0;">
        <strong style="color:#818cf8;">Task:</strong> {current_data['task']}
    </p>
    """, unsafe_allow_html=True)

    with st.expander("📥 Sample Input", expanded=False):
        st.code(current_data['sample_input'], language="text")

    with st.expander("📋 Principles Checked", expanded=False):
        for p in current_data["principles"]:
            st.markdown(
                f'<div style="display:flex; align-items:flex-start; gap:8px; margin:6px 0;">'
                f'<span style="color:#6366f1; font-weight:600; font-size:16px;">•</span>'
                f'<div><strong style="color:#e2e8f0; font-size:13px;">{p["name"]}</strong>'
                f'<span style="color:#64748b; font-size:13px;"> — {p["description"]}</span></div></div>',
                unsafe_allow_html=True,
            )

    st.markdown("</div>", unsafe_allow_html=True)

    # ── Card: Prompt Editor ──
    st.markdown("<div class='glass'>", unsafe_allow_html=True)
    st.markdown("<div class='section-label'>Your Prompt</div>", unsafe_allow_html=True)

    prompt_val = st.text_area(
        "Editor",
        value=st.session_state.student_prompt,
        placeholder="Craft your prompt here... Be specific about role, instructions, and desired output format.",
        height=280,
        label_visibility="collapsed",
        key="prompt_input",
    )
    st.session_state.student_prompt = prompt_val

    b1, b2 = st.columns([3, 1])
    with b1:
        can_submit = len(prompt_val.strip()) > 0 and not st.session_state.submitting
        if st.button("🩺 Submit for Examination", type="primary", use_container_width=True, disabled=not can_submit):
            st.session_state.submitting = True
            st.rerun()
    with b2:
        if st.button("Clear", use_container_width=True):
            st.session_state.student_prompt = ""
            st.session_state.verdict = None
            st.session_state.live_output = None
            st.session_state.submitting = False
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════
# RIGHT COLUMN
# ═══════════════════════════════════════════════════════════════════════════
with right_col:

    # ── Handle submission ──
    if st.session_state.submitting and st.session_state.student_prompt.strip():
        with st.spinner("🔄 Running your prompt..."):
            live = run_prompt(st.session_state.student_prompt, current_data["sample_input"])
            st.session_state.live_output = live

        with st.spinner("🔬 Examiner is grading..."):
            v = grade_prompt(
                st.session_state.domain,
                st.session_state.current_level,
                st.session_state.student_prompt,
                current_data["sample_input"],
                live,
            )
            st.session_state.verdict = v
            st.session_state.last_run_level = st.session_state.current_level
            st.session_state.submitting = False
            st.rerun()

    # ── Display results ──
    if st.session_state.verdict is not None and st.session_state.last_run_level == st.session_state.current_level:
        v = st.session_state.verdict
        is_pass = v.get("verdict") == "pass"

        # Verdict header
        cls = "pass" if is_pass else "revise"
        icon = "✅" if is_pass else "🔄"
        title = f"{icon} Level {st.session_state.current_level} — {'Passed' if is_pass else 'Needs Revision'}"
        sub = "Your prompt meets all principles!" if is_pass else "The examiner sees room for improvement."
        st.markdown(f'<div class="verdict-box {cls}"><h2>{title}</h2><p>{sub}</p></div>', unsafe_allow_html=True)

        # Principles
        st.markdown(f"<div class='section-label' style='margin-top:16px;'>Principles Breakdown</div>", unsafe_allow_html=True)

        for p in v.get("principles", []):
            p_pass = p.get("pass", False)
            p_name = p.get("name", "?")
            weakness = p.get("weakness", "")
            question = p.get("question", "")

            cls2 = "pass" if p_pass else "fail"
            icon2 = "✅" if p_pass else "❌"
            color2 = "#34d399" if p_pass else "#f87171"

            st.markdown(
                f'<div class="principle-item {cls2}">'
                f'<span style="font-size:15px;">{icon2}</span>'
                f'<strong style="color:{color2}; margin-left:8px; font-size:14px;">{p_name}</strong>'
                f'<span style="color:#64748b; font-size:13px;"> — {"passed" if p_pass else "failed"}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

            if not p_pass and weakness:
                st.markdown(
                    f'<div class="weakness-card">'
                    f'<strong style="color:#fb923c;">Weakness:</strong> '
                    f'<code>{weakness}</code></div>',
                    unsafe_allow_html=True,
                )
            if not p_pass and question:
                st.markdown(f'<div class="question-card">{question}</div>', unsafe_allow_html=True)

        # Parse errors
        if "_parse_error" in v:
            st.warning("⚠️ Examiner response had formatting issues.")
            with st.expander("Raw response"):
                st.text(v["_parse_error"][:1200])
        if "_error" in v:
            st.error(f"Examiner error: {v['_error']}")

        # Live output
        st.markdown(f"<div class='section-label' style='margin-top:18px;'>Live Model Output</div>", unsafe_allow_html=True)
        if st.session_state.live_output:
            if st.session_state.live_output.startswith("ERROR"):
                st.error(st.session_state.live_output)
            else:
                st.markdown(f'<div class="output-panel">{st.session_state.live_output}</div>', unsafe_allow_html=True)

        # Pass actions — show success popup inline on the right side
        if is_pass:
            level_name = current_data.get('name', '')
            st.markdown(f"""
            <div style="text-align:center; background:linear-gradient(135deg,rgba(16,185,129,0.12),rgba(5,150,105,0.05)); border:1px solid rgba(16,185,129,0.20); border-radius:16px; padding:24px 20px; margin-bottom:16px;">
                <div style="font-size:48px; margin-bottom:6px;">🎉</div>
                <h3 style="color:#34d399; font-weight:700; font-size:20px; margin:0 0 4px 0;">Level {st.session_state.current_level} — Passed!</h3>
                <p style="color:#94a3b8; font-size:14px; margin:0; line-height:1.5;">
                    Your prompt cleared all checks.<br>
                    <strong style="color:#818cf8;">{level_name}</strong> technique — conquered!
                </p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<div style='margin-top:20px;'>", unsafe_allow_html=True)
            if st.session_state.current_level < get_max_level():
                if st.button(
                    f"🚀 Continue to Level {st.session_state.current_level + 1}",
                    type="primary",
                    use_container_width=True,
                ):
                    next_lvl = st.session_state.current_level + 1
                    st.session_state.current_level = next_lvl
                    if next_lvl > st.session_state.unlocked_level:
                        st.session_state.unlocked_level = next_lvl
                    st.session_state.verdict = None
                    st.session_state.live_output = None
                    st.session_state.student_prompt = ""
                    st.session_state.submitting = False
                    st.balloons()
                    st.rerun()
            else:
                if st.button("🏆 All 5 Levels Complete! 🎉", type="primary", use_container_width=True):
                    st.balloons()
                    st.success("🎉 You've mastered all 5 prompt-engineering techniques!")
                    st.session_state.verdict = None
                    st.session_state.current_level = 1
                    st.session_state.unlocked_level = 1
                    st.session_state.student_prompt = ""
                    st.session_state.submitting = False
                    st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

    elif st.session_state.verdict is None and not st.session_state.submitting:
        # Empty state
        domain_icon = get_domain_icon(st.session_state.domain)
        st.markdown(f"""
        <div class="glass empty-state">
            <span>{domain_icon}</span>
            <h3>Awaiting Your Prompt</h3>
            <p>Write a prompt for <strong style="color:#818cf8;">{st.session_state.domain}</strong> on the left,
            then click <strong style="color:#6366f1;">Submit for Examination</strong> to get graded.</p>
        </div>
        """, unsafe_allow_html=True)

    elif st.session_state.submitting:
        st.markdown(f"""
        <div class="glass empty-state">
            <span>⏳</span>
            <h3>Processing...</h3>
            <p>Running your prompt and analyzing the results.</p>
        </div>
        """, unsafe_allow_html=True)

# ── Footer ──
st.markdown("""
<div style="text-align:center; padding: 28px 0 8px 0;">
    <span style="color:rgba(255,255,255,0.15); font-size:13px; font-weight:400;">
        Prompt Doctor · Built with ❤️ for prompt engineers
    </span>
</div>
""", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)  # end content-wrapper