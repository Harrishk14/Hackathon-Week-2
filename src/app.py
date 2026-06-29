import os
import streamlit as st
from rag_pipeline import TNGovUltimateCRAGPipeline

# -----------------------------------------------------------------------------
# 1. Page Configuration & Futuristic Seamless Glassmorphism Styling
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="TN AI Citizen Portal",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom injection CSS to craft a transparent, glowing glass UI layer
st.markdown("""
    <style>
    /* Force background seamlessly across ALL Streamlit structural divs */
    .stApp, [data-testid="stHeader"], [data-testid="stAppViewContainer"], .main {
        background: radial-gradient(circle at 50% 50%, #1e1b4b 0%, #0f0f17 100%) !important;
        color: #f8fafc !important;
    }
    
    /* Remove default Streamlit top decoration line entirely */
    [data-testid="stHeader"] {
        background-color: transparent !important;
    }
    
    /* Transforming the Sidebar into a premium frosted glass pane */
    [data-testid="stSidebar"] {
        background: rgba(255, 255, 255, 0.03) !important;
        backdrop-filter: blur(16px) saturate(120%) !important;
        -webkit-backdrop-filter: blur(16px) saturate(120%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.07) !important;
    }
    
    /* Central transparent glass dashboard banner */
    .glass-header {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        padding: 30px;
        border-radius: 20px;
        color: #ffffff;
        margin-bottom: 30px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        display: flex;
        align-items: center;
        gap: 24px;
    }
    
    /* Glass Telemetry and Source References Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.02);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.06);
        padding: 18px;
        border-radius: 14px;
        margin-bottom: 15px;
        box-shadow: 0 4px 20px 0 rgba(0, 0, 0, 0.2);
    }
    
    .source-pill {
        padding: 10px 14px;
        background: rgba(16, 185, 129, 0.08);
        border: 1px solid rgba(16, 185, 129, 0.2);
        border-radius: 8px;
        margin-bottom: 8px;
        display: block;
        transition: all 0.3s ease;
    }
    .source-pill:hover {
        background: rgba(16, 185, 129, 0.15);
        border-color: rgba(16, 185, 129, 0.4);
        transform: translateX(4px);
    }
    
    /* Making Interactive Chat Box Input beautiful and matching the glass theme */
    [data-testid="stChatInput"] {
        background-color: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        backdrop-filter: blur(8px) !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2) !important;
    }
    
    /* Target the chat box sticky footer section container explicitly to stop it from going solid black */
    [data-testid="stBottomBlockContainer"] {
        background: transparent !important;
    }
    
    /* HIGHLY ATTRACTIVE PREMIUM BUTTONS OVERRIDE */
    .stButton>button {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(147, 51, 234, 0.1) 100%) !important;
        color: #e2e8f0 !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 10px !important;
        padding: 10px 20px !important;
        font-weight: 600 !important;
        letter-spacing: 0.5px !important;
        transition: all 0.4s cubic-bezier(0.165, 0.84, 0.44, 1) !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1) !important;
    }
    
    /* Glowing neon hover effect on attractive buttons click matrices */
    .stButton>button:hover {
        background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%) !important;
        color: #ffffff !important;
        border-color: transparent !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(99, 102, 241, 0.4) !important;
    }
    
    /* Custom clean styling overrides for chat bubble elements to fit dark space */
    [data-testid="stChatMessage"] {
        background-color: rgba(255, 255, 255, 0.01) !important;
        border: 1px solid rgba(255, 255, 255, 0.04) !important;
        border-radius: 14px !important;
        margin-bottom: 12px !important;
    }
    [data-testid="stChatMessageUser"] {
        background-color: rgba(99, 102, 241, 0.05) !important;
        border: 1px solid rgba(99, 102, 241, 0.15) !important;
    }
    
    /* Typography adjustments for standard widgets */
    h1, h2, h3, h4, p, span, label { color: #f8fafc !important; }
    small { color: #94a3b8 !important; }
    </style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. Engine State Hooks
# -----------------------------------------------------------------------------
@st.cache_resource
def load_engine():
    return TNGovUltimateCRAGPipeline()

try:
    bot_engine = load_engine()
except Exception as e:
    st.error(f"Engine initialization error: {e}")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_cost" not in st.session_state:
    st.session_state.session_cost = 0.0

# -----------------------------------------------------------------------------
# 3. Transparent Frosted Glass Sidebar Panel Dashboard
# -----------------------------------------------------------------------------
with st.sidebar:
    # Branding Section with official emblem logo
    brand_col1, brand_col2 = st.columns([1, 3])
    with brand_col1:
        st.image("https://www.tn.gov.in/sites/default/Tamil_Nadu_emb.png", width=60)
    with brand_col2:
        st.markdown("<h3 style='margin:0; padding-top:8px; background: linear-gradient(to right, #60a5fa, #c084fc); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>Tamil Nadu</h3>", unsafe_allow_html=True)
        st.caption("🤖 Advanced AI Assistant Portal")
        
    st.markdown("<div style='margin: 15px 0; opacity:0.1; border-top: 1px solid white;'></div>", unsafe_allow_html=True)
    
    # Attractive Navigation/Query Chips
    st.markdown("<p style='font-size:0.9rem; font-weight:600; color:#94a3b8; text-transform:uppercase;'>💡 Prompt Presets</p>", unsafe_allow_html=True)
    quick_prompts = [
        "What is the exact cash prize for Chief Minister Merit Award?",
        "Tell me about the Annal Gandhi Memorial Award.",
        "What forms are available for the IT Department?"
    ]
    
    for q in quick_prompts:
        if st.button(q, key=f"glass_btn_{q}", use_container_width=True):
            st.session_state.active_query = q

    st.markdown("<div style='margin: 15px 0; opacity:0.1; border-top: 1px solid white;'></div>", unsafe_allow_html=True)
    
    # Styled Glass Telemetry Node
    st.markdown("<p style='font-size:0.9rem; font-weight:600; color:#94a3b8; text-transform:uppercase;'>📊 Live Cost Matrix</p>", unsafe_allow_html=True)
    st.markdown(f"""
        <div class='glass-card'>
            <small style='color: #94a3b8; font-weight: 500;'>Accumulated Session Expense</small>
            <h2 style='color: #38bdf8; margin: 5px 0 0 0; font-family: monospace;'>${st.session_state.session_cost:.5f}</h2>
            <div style='margin-top: 10px; font-size: 0.75rem; color: #34d399; display:flex; align-items:center; gap:6px;'>
                <span style='height:8px; width:8px; background-color:#34d399; border-radius:50%; display:inline-block; box-shadow:0 0 8px #34d399;'></span>
                LangSmith Secure Stream Active
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    if st.button("🗑️ Clear Context & Cache", use_container_width=True):
        st.session_state.messages = []
        history_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "db", "chat_history", "user_session_1.json")
        if os.path.exists(history_file):
            try:
                os.remove(history_file)
            except:
                pass
        st.rerun()

# -----------------------------------------------------------------------------
# 4. Glassmorphism Central Chat Window Presentation
# -----------------------------------------------------------------------------
st.markdown("""
    <div class='glass-header'>
        <div style='font-size: 2.8rem; filter: drop-shadow(0 0 10px rgba(56,189,248,0.5));'>🏛️</div>
        <div>
            <h2 style='margin: 0; background: linear-gradient(to right, #ffffff, #93c5fd); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>AI Assistant Dashboard</h2>
        </div>
    </div>
""", unsafe_allow_html=True)

# Render conversation logs inside transparent custom panels
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("sources"):
            with st.expander("📚 Verified Reference Maps", expanded=False):
                for src in msg["sources"]:
                    st.markdown(f"<div class='source-pill'>🔗 <a href='{src}' target='_blank' style='color:#34d399; text-decoration:none; font-weight:500;'>{src}</a></div>", unsafe_allow_html=True)

# Process active prompt preset chips inputs injection
user_input = st.chat_input("Query the system database regarding citizen forms, guidelines or codes...")
if hasattr(st.session_state, "active_query") and st.session_state.active_query:
    user_input = st.session_state.active_query
    st.session_state.active_query = None

if user_input:
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    with st.chat_message("assistant"):
        with st.spinner("Executing Hybrid-Search & CRAG Data Audit..."):
            payload = bot_engine.query_bot(user_input, session_key="user_session_1")
            st.markdown(payload["answer"])
            
            if payload["sources"] and "CRAG_FALLBACK_ALERT" not in str(payload["answer"]):
                with st.expander("📚 Verified Reference Maps", expanded=False):
                    for src in payload["sources"]:
                        st.markdown(f"<div class='source-pill'>🔗 <a href='{src}' target='_blank' style='color:#34d399; text-decoration:none; font-weight:500;'>{src}</a></div>", unsafe_allow_html=True)
                        
    st.session_state.session_cost += payload["metrics"]["cost"]
    st.session_state.messages.append({
        "role": "assistant", 
        "content": payload["answer"],
        "sources": payload["sources"]
    })
    st.rerun()