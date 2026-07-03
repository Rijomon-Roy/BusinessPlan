import streamlit as st
import sys
import os
import contextlib
import logging
import threading
import queue
import time
from config import get_llm
from crew import run_business_plan_crew

# 1. Page Configuration (Must be called first)
st.set_page_config(
    page_title="Business Plan Generator AI",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# 2. Theme Toggle Pattern
if "theme" not in st.session_state:
    st.session_state.theme = "dark"

def toggle_theme():
    st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"

IS_DARK = st.session_state.theme == "dark"

# 3. CSS Design System (Theme-aware variables)
bg = "#09090b" if IS_DARK else "#ffffff"
bg_subtle = "#0c0c0f" if IS_DARK else "#f9fafb"
card = "#0c0c0f" if IS_DARK else "#ffffff"
border = "#1e1e24" if IS_DARK else "#e4e4e7"
text = "#fafafa" if IS_DARK else "#09090b"
text_muted = "#a1a1aa" if IS_DARK else "#71717a"
accent = "#2563eb"
radius = "10px"

css = f"""
<style>
    /* Hide Streamlit chrome */
    header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stToolbar"],
    [data-testid="stDecoration"], [data-testid="stStatusWidget"], .stDeployButton,
    div[data-testid="stSidebarCollapsedControl"] {{
        display: none !important;
    }}

    /* Global App Styling */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"], .main, .block-container, section[data-testid="stMain"] {{
        background-color: {bg} !important;
        color: {text} !important;
        font-family: 'DM Sans', -apple-system, sans-serif !important;
    }}
    
    .block-container {{
        padding: 2rem 3rem 3rem !important;
        max-width: 1200px !important;
    }}

    /* Card styling */
    .card-wrap {{
        background: {card};
        border: 1px solid {border};
        border-radius: {radius};
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: {"none" if IS_DARK else "0 1px 3px rgba(0,0,0,0.04), 0 1px 2px rgba(0,0,0,0.03)"};
    }}

    .card-title {{
        font-size: 1.1rem;
        font-weight: 600;
        color: {text};
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        gap: 8px;
    }}

    .card-subtitle {{
        font-size: 0.85rem;
        color: {text_muted};
        margin-bottom: 1rem;
    }}

    /* Log Console styling */
    .log-console {{
        background-color: #000000 !important;
        color: #00ff00 !important;
        font-family: 'JetBrains Mono', monospace !important;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid {border};
        font-size: 0.85rem;
        max-height: 300px;
        overflow-y: auto;
    }}

    /* Custom input styling overrides */
    div[data-baseweb="input"] {{
        background-color: {bg_subtle} !important;
        border-color: {border} !important;
    }}
    
    textarea {{
        background-color: {bg_subtle} !important;
        color: {text} !important;
        border-color: {border} !important;
    }}
</style>
"""
st.markdown(css, unsafe_allow_html=True)

# 4. Thread-Safe Log Buffer and Stdout Redirector
class LogBuffer:
    def __init__(self):
        self.lock = threading.Lock()
        self.buffer = []

    def write(self, message):
        if message.strip():
            clean_msg = message
            for code in ["\x1b[1m", "\x1b[0m", "\x1b[32m", "\x1b[31m", "\x1b[30m", "\x1b[34m", "\x1b[35m", "\x1b[36m", "\x1b[37m", "\x1b[33m"]:
                clean_msg = clean_msg.replace(code, "")
            with self.lock:
                self.buffer.append(clean_msg)

    def get_logs(self):
        with self.lock:
            return "".join(self.buffer[-25:])

    def clear(self):
        with self.lock:
            self.buffer.clear()

if "log_buffer" not in st.session_state:
    st.session_state.log_buffer = LogBuffer()

class StdoutRedirector:
    def __init__(self, log_buffer):
        self.log_buffer = log_buffer
        self.terminal = sys.stdout

    def write(self, message):
        self.terminal.write(message)
        self.log_buffer.write(message)

    def flush(self):
        self.terminal.flush()

# 5. Header with brand and theme toggle
head_left, head_right = st.columns([9, 1])
with head_left:
    st.markdown(f"""
    <div style='display: flex; align-items: center; gap: 12px; margin-bottom: 2rem;'>
        <div style='background-color: {accent}; color: white; width: 36px; height: 36px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 1.25rem;'>◆</div>
        <div>
            <h1 style='margin: 0; font-size: 1.85rem; font-weight: 700; color: {text}; letter-spacing: -0.02em;'>Business Plan Generator AI</h1>
            <p style='margin: 0; font-size: 0.9rem; color: {text_muted};'>Orchestrate multiple CrewAI agents to build executive-ready business proposals</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
with head_right:
    theme_label = "☀️ Light" if IS_DARK else "🌙 Dark"
    st.button(theme_label, on_click=toggle_theme, use_container_width=True)

# 6. Sidebar or Warning for Missing Keys
gemini_key = os.getenv("GEMINI_API_KEY")
openai_key = os.getenv("OPENAI_API_KEY")

if not gemini_key and not openai_key:
    st.warning("⚠️ No API keys found! Please create a `.env` file containing `GEMINI_API_KEY` or `OPENAI_API_KEY` in the workspace folder.")

# 7. Main Grid Layout
col_input, col_output = st.columns([1, 1.3])

# Starter ideas dictionary
STARTER_IDEAS = {
    "EcoClean": "A monthly subscription service delivering 100% biodegradable and zero-plastic home cleaning kits directly to consumers.",
    "FitBites AI": "A smart nutrition app that integrates with wearables to design and order hyper-personalized weekly meal preps from local kitchens.",
    "EduQuest VR": "An educational virtual reality platform that offers interactive, gamified history and science lab simulations for middle schoolers."
}

with col_input:
    st.markdown(f"""
    <div class="card-wrap">
        <div class="card-title">💡 Define Your Startup</div>
        <div class="card-subtitle">Enter details below or click one of our starter templates to autofill.</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Selection of starter ideas
    selected_starter = st.selectbox(
        "💡 Quick-start Templates:",
        ["Custom Startup Idea"] + list(STARTER_IDEAS.keys())
    )
    
    default_name = ""
    default_idea = ""
    if selected_starter != "Custom Startup Idea":
        default_name = selected_starter
        default_idea = STARTER_IDEAS[selected_starter]

    business_name = st.text_input(
        "Business / Brand Name", 
        value=default_name,
        placeholder="e.g. EcoClean, FitBites, etc."
    )
    
    startup_idea = st.text_area(
        "Describe your startup idea", 
        value=default_idea,
        placeholder="e.g. A subscription service for eco-friendly home cleaning products.",
        height=150
    )
    
    generate_btn = st.button(
        "🚀 Generate Business Plan", 
        type="primary", 
        use_container_width=True,
        disabled=(not business_name or not startup_idea)
    )

with col_output:
    if generate_btn:
        st.markdown(f"""
        <div class="card-wrap">
            <div class="card-title">⚙️ Agent Collaboration Console</div>
            <div class="card-subtitle">Watch the Business Analyst, Market Researcher, and Writer collaborate in real-time.</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Clear the log buffer before starting
        st.session_state.log_buffer.clear()
        
        # Create visual log space
        log_placeholder = st.empty()
        
        # Queue for passing the results back from the background thread
        result_queue = queue.Queue()
        
        def run_crew_thread(name, idea, q):
            try:
                res = run_business_plan_crew(name, idea)
                q.put(("SUCCESS", res))
            except Exception as e:
                q.put(("ERROR", e))

        # Start thread
        thread = threading.Thread(
            target=run_crew_thread,
            args=(business_name, startup_idea, result_queue)
        )
        
        # Redirect stdout globally during this run
        redirector = StdoutRedirector(st.session_state.log_buffer)
        old_stdout = sys.stdout
        sys.stdout = redirector
        
        # Execute sequentially
        with st.status("Orchestrating AI agents...", expanded=True) as status_box:
            try:
                thread.start()
                
                # Loop while thread is active to read logs and update UI in real-time
                while thread.is_alive():
                    log_placeholder.text_area(
                        label="Agent Activity Stream",
                        value=st.session_state.log_buffer.get_logs(),
                        height=300,
                        disabled=True,
                        key=f"console_{time.time()}"
                    )
                    time.sleep(0.5)
                
                # Wait for thread to finish completely and restore stdout
                thread.join()
                sys.stdout = old_stdout
                
                # Retrieve the result
                status_code, result = result_queue.get()
                
                if status_code == "SUCCESS":
                    status_box.update(label="Business Plan Completed!", state="complete", expanded=False)
                    # In CrewAI, kickoff returns a CrewOutput object, we can cast it to string
                    st.session_state["generated_plan"] = str(result)
                    st.session_state["last_business_name"] = business_name
                else:
                    raise result
                
            except Exception as e:
                sys.stdout = old_stdout
                status_box.update(label="Workflow Failed", state="error", expanded=True)
                st.error(f"An error occurred during agent execution: {str(e)}")
                logging.exception("Agent execution failed")
    
    # 8. Display Output Plan if exists
    if "generated_plan" in st.session_state:
        st.markdown(f"""
        <div class="card-wrap">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <div class="card-title" style="margin-bottom: 0;">📄 Final Business Plan: {st.session_state.get('last_business_name', '')}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Download button
        st.download_button(
            label="📥 Download Business Plan (Markdown)",
            data=st.session_state["generated_plan"],
            file_name=f"{st.session_state.get('last_business_name', 'business_plan').lower().replace(' ', '_')}_plan.md",
            mime="text/markdown",
            use_container_width=True
        )
        
        # Display the formatted markdown
        st.markdown(st.session_state["generated_plan"])
    else:
        st.info("Your final business plan will be displayed here once generated.")
