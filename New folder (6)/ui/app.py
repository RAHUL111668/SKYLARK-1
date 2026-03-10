import streamlit as st
import os
import sys
import time

# Add root folder to python path so it finds 'agent'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.agent import BIAgent

# Must be the first streamlit call
st.set_page_config(
    page_title="Skylark Business Intelligence",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load CSS
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), 'style.css')
    try:
        with open(css_path, 'r') as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        pass

load_css()

# Initialize Agent
@st.cache_resource
def get_agent():
    return BIAgent()

agent = get_agent()

# Sidebar (Light Theme)
with st.sidebar:
    st.markdown("### 📊 Skylark BI")
    st.markdown("Your intelligent proxy to operational and sales data.")
    
    st.divider()
    
    st.markdown("**Projects**")
    st.button("New Analysis Project", use_container_width=True)
    
    st.divider()
    
    st.markdown("**Settings & Help**")
    st.button("⚙️ Settings", use_container_width=True)
    st.button("❓ Help", use_container_width=True)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# If no messages, show the welcome screen (Empty State)
if len(st.session_state.messages) == 0:
    st.markdown("<h1>Welcome to Skylark BI</h1>", unsafe_allow_html=True)
    st.markdown("<div class='centered-subheader'>Get started by assigning a task and Chat can do the rest. Not sure where to start?</div>", unsafe_allow_html=True)
    
    # 2x2 Grid for recommended prompts
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📈 What's our total pipeline value?"):
            st.session_state.preset_prompt = "What is our total pipeline value?"
            st.rerun()
        if st.button("🏭 Revenue by Sector"):
            st.session_state.preset_prompt = "Which sector generates the most revenue?"
            st.rerun()
            
    with col2:
        if st.button("⚠️ Delayed Projects"):
            st.session_state.preset_prompt = "Do we have any delayed work orders?"
            st.rerun()
        if st.button("📋 Executive Summary", type="primary"):
            st.session_state.preset_prompt = "Generate the Weekly Leadership Update."
            st.rerun()
            
    # Add whitespace pushing chat input to bottom visually
    st.markdown("<br><br><br>", unsafe_allow_html=True)

else:
    # Hide the big welcome header if we are chatting
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# React to user input
# Handle preset prompt clicks
prompt = st.chat_input("Ask a business question...")

# If a preset prompt was clicked on the welcome screen, use that
if "preset_prompt" in st.session_state:
    prompt = st.session_state.preset_prompt
    del st.session_state.preset_prompt

if prompt:
    # Display user message
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Generate assistant response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing data..."):
            if "leadership update" in prompt.lower() or "executive summary" in prompt.lower():
                response = agent.get_leadership_update()
            else:
                response = agent.process_query(prompt)
            st.markdown(response)
    
    # Save to history
    st.session_state.messages.append({"role": "assistant", "content": response})
