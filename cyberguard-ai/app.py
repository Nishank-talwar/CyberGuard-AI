"""
app.py — CyberGuard AI
Main Streamlit application. Provides a dark-themed cybersecurity advisor
chatbot with phishing URL scanning, role-based responses, and session memory.
"""

import random
import streamlit as st
from chatbot import get_response
from phishing_detector import scan_url
from threat_tips import THREAT_TIPS


# ═══════════════════════════════════════════════
# PAGE CONFIGURATION
# ═══════════════════════════════════════════════
st.set_page_config(
    page_title="CyberGuard AI — Cybersecurity Advisor",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ═══════════════════════════════════════════════
# CUSTOM CSS — Dark theme with cybersecurity aesthetic
# ═══════════════════════════════════════════════
st.markdown("""
<style>
    /* ── Import Google Font ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* ── Global dark theme ── */
    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* ── Header styling ── */
    .main-header {
        text-align: center;
        padding: 1.5rem 0 0.5rem 0;
    }
    .main-header h1 {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00d4ff, #7b2ff7, #ff2d55);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.25rem;
    }
    .main-header p {
        color: #8892a4;
        font-size: 1.05rem;
        margin-top: 0;
    }

    /* ── Threat of the Day card ── */
    .threat-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        border: 1px solid #2a3a5c;
        border-left: 4px solid #00d4ff;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        margin: 1rem 0 1.5rem 0;
        color: #e0e6ed;
        font-size: 1rem;
        line-height: 1.6;
    }
    .threat-card .card-title {
        font-weight: 600;
        color: #00d4ff;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 0.5rem;
    }

    /* ── Phishing scanner result cards ── */
    .scan-result {
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        margin: 1rem 0;
        color: #e0e6ed;
        line-height: 1.6;
    }
    .scan-safe {
        background: linear-gradient(135deg, #0d2818, #1a4731);
        border: 1px solid #2d6a4f;
        border-left: 4px solid #40c057;
    }
    .scan-suspicious {
        background: linear-gradient(135deg, #2d1f00, #4a3500);
        border: 1px solid #6d5200;
        border-left: 4px solid #ffc107;
    }
    .scan-phishing {
        background: linear-gradient(135deg, #2d0a0a, #4a1111);
        border: 1px solid #6d2020;
        border-left: 4px solid #ff2d55;
    }
    .score-badge {
        display: inline-block;
        font-size: 2rem;
        font-weight: 700;
        margin-right: 0.5rem;
    }
    .flag-item {
        padding: 0.3rem 0;
        font-size: 0.95rem;
    }

    /* ── Sidebar styling ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1117 0%, #161b22 100%);
        border-right: 1px solid #21262d;
    }
    section[data-testid="stSidebar"] .stMarkdown h2 {
        color: #00d4ff;
    }

    /* ── Role badge ── */
    .role-badge {
        background: linear-gradient(135deg, #7b2ff7, #5b1fd4);
        color: white;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
        margin: 0.5rem 0;
    }

    /* ── Parameter info box ── */
    .param-info {
        background: #161b22;
        border: 1px solid #21262d;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        font-size: 0.8rem;
        color: #8b949e;
        margin-top: 0.5rem;
        line-height: 1.5;
    }

    /* ── Divider ── */
    .custom-divider {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #2a3a5c, transparent);
        margin: 1.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# SESSION STATE INITIALIZATION
# ═══════════════════════════════════════════════

# Chat history stores the full conversation for Gemini's context window
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Display messages store role + content for rendering in the UI
if "display_messages" not in st.session_state:
    st.session_state.display_messages = []

# Threat of the Day — picked once per session, stays constant
if "threat_tip" not in st.session_state:
    st.session_state.threat_tip = random.choice(THREAT_TIPS)

# Default role
if "role" not in st.session_state:
    st.session_state.role = "Student"


# ═══════════════════════════════════════════════
# SIDEBAR — Settings & Controls
# ═══════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🛡️ CyberGuard AI")
    st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

    # ── Role selector ──
    st.markdown("### 🎭 Your Role")
    role = st.selectbox(
        "Select your cybersecurity role:",
        options=["Student", "SOC Analyst", "Pentester"],
        index=["Student", "SOC Analyst", "Pentester"].index(st.session_state.role),
        help="CyberGuard adapts its response depth and terminology based on your role.",
    )
    st.session_state.role = role

    role_descriptions = {
        "Student": "📚 Simple explanations with analogies and learning resources.",
        "SOC Analyst": "🔍 Technical depth with MITRE ATT&CK references and detection strategies.",
        "Pentester": "⚔️ Offensive context with tool references and exploitation techniques.",
    }
    st.markdown(f'<div class="role-badge">{role}</div>', unsafe_allow_html=True)
    st.caption(role_descriptions[role])

    st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

    # ── Model parameters ──
    st.markdown("### ⚙️ Model Parameters")

    temperature = st.slider(
        "Temperature",
        min_value=0.1,
        max_value=1.0,
        value=0.3,
        step=0.1,
        help="Controls response randomness. Lower = more factual and focused. Higher = more creative.",
    )

    top_p = st.slider(
        "Top-p (Nucleus Sampling)",
        min_value=0.1,
        max_value=1.0,
        value=0.85,
        step=0.05,
        help="Controls diversity. Lower = more predictable. Higher = wider vocabulary selection.",
    )

    st.markdown(f"""
    <div class="param-info">
        <strong>Current Settings:</strong><br>
        🌡️ Temperature: <code>{temperature}</code><br>
        🎯 Top-p: <code>{top_p}</code><br>
        📝 Max Tokens: <code>1024</code><br>
        🤖 Model: <code>gemini-3-flash-preview</code>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

    # ── Clear chat button ──
    st.markdown("### 🗑️ Session Controls")
    if st.button("🧹 Clear Chat History", use_container_width=True, type="primary"):
        st.session_state.chat_history = []
        st.session_state.display_messages = []
        st.session_state.threat_tip = random.choice(THREAT_TIPS)
        st.rerun()

    st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

    # ── About section ──
    st.markdown("### ℹ️ About")
    st.caption(
        "CyberGuard AI is an intelligent cybersecurity advisor powered by "
        "Google Gemini. It provides domain-specific guidance on threats, "
        "vulnerabilities, phishing detection, and security best practices."
    )
    st.caption("Built with ❤️ using Streamlit + Gemini API")


# ═══════════════════════════════════════════════
# MAIN AREA — Header
# ═══════════════════════════════════════════════
st.markdown("""
<div class="main-header">
    <h1>🛡️ CyberGuard AI</h1>
    <p>Your Intelligent Cybersecurity Advisor — Ask anything about cyber threats, 
    vulnerabilities, phishing, and digital safety.</p>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# THREAT OF THE DAY WIDGET
# ═══════════════════════════════════════════════
st.markdown(f"""
<div class="threat-card">
    <div class="card-title">🔔 Threat of the Day</div>
    {st.session_state.threat_tip}
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# PHISHING URL SCANNER — Expander section
# ═══════════════════════════════════════════════
with st.expander("🔍 Phishing URL Scanner — Paste a URL to analyze", expanded=False):
    st.markdown(
        "Enter any URL below to scan it for phishing indicators. "
        "This scanner runs **entirely offline** using heuristic analysis — no data is sent externally."
    )

    url_input = st.text_input(
        "URL to scan:",
        placeholder="e.g., https://paypa1-secure-login.xyz/verify?id=123",
        label_visibility="collapsed",
    )

    if st.button("🔎 Scan URL", use_container_width=True):
        if url_input.strip():
            result = scan_url(url_input.strip())

            # Choose styling class based on risk level
            if "Safe" in result["risk_level"]:
                css_class = "scan-safe"
            elif "Suspicious" in result["risk_level"]:
                css_class = "scan-suspicious"
            else:
                css_class = "scan-phishing"

            # Build the flags HTML
            flags_html = "".join(
                f'<div class="flag-item">{flag}</div>' for flag in result["flags"]
            )

            st.markdown(f"""
            <div class="scan-result {css_class}">
                <div style="display: flex; align-items: center; margin-bottom: 0.8rem;">
                    <span class="score-badge">{result['risk_score']}</span>
                    <span style="font-size: 1.1rem;">/ 100 Risk Score — <strong>{result['risk_level']}</strong></span>
                </div>
                <div style="font-weight: 600; margin-bottom: 0.5rem; color: #b0b8c4;">Findings:</div>
                {flags_html}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning("Please enter a URL to scan.")


st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)


# ═══════════════════════════════════════════════
# CHAT INTERFACE — Message history display
# ═══════════════════════════════════════════════

# Render all previous messages
for msg in st.session_state.display_messages:
    with st.chat_message(msg["role"], avatar="🧑‍💻" if msg["role"] == "user" else "🛡️"):
        st.markdown(msg["content"])


# ═══════════════════════════════════════════════
# CHAT INPUT — User message handling
# ═══════════════════════════════════════════════
user_input = st.chat_input(
    f"Ask CyberGuard anything about cybersecurity... (Role: {st.session_state.role})"
)

if user_input:
    # ── Display the user's message immediately ──
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(user_input)

    # ── Save to display messages ──
    st.session_state.display_messages.append({"role": "user", "content": user_input})

    # ── Get response from Gemini with full conversation history ──
    with st.chat_message("assistant", avatar="🛡️"):
        with st.spinner("CyberGuard is analyzing..."):
            response = get_response(
                user_message=user_input,
                chat_history=st.session_state.chat_history,
                role=st.session_state.role,
                temperature=temperature,
                top_p=top_p,
            )
        st.markdown(response)

    # ── Update display messages ──
    st.session_state.display_messages.append({"role": "assistant", "content": response})

    # ── Update Gemini conversation history (session memory) ──
    # Gemini expects 'role' as 'user' or 'model' and 'parts' as a list of strings
    st.session_state.chat_history.append({"role": "user", "parts": [user_input]})
    st.session_state.chat_history.append({"role": "model", "parts": [response]})
