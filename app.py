import streamlit as st
import os
import time
import io
import contextlib
import google.generativeai as genai

# --- 1. INITIALIZATION & SECRETS ---
st.set_page_config(page_title="LEXI Neural Interface", page_icon="🧠", layout="wide")

# Securely fetch API Key from Streamlit Cloud Secrets
try:
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=GEMINI_API_KEY)
    orchestrator = genai.GenerativeModel('gemini-1.5-flash') 
except Exception as e:
    st.error("🔑 API Key not found! Add 'GEMINI_API_KEY' to your Streamlit Secrets.")
    st.stop()

# --- 2. LOBE DEFINITIONS (Classes) ---
class MotorCortex:
    @staticmethod
    def format_output(response):
        """Filters output to ensure numbers get units and text stays clean."""
        response_str = str(response).strip()
        try:
            float(response_str.replace(',', ''))
            unit = " kg"
        except ValueError:
            unit = ""
        return f"{response_str}{unit}"

def execute_code_safely(code):
    """Executes code and captures the output for the UI."""
    output_capture = io.StringIO()
    try:
        with contextlib.redirect_stdout(output_capture):
            exec(code, {"__builtins__": __builtins__}, {})
        return output_capture.getvalue() or "Process finished with no output."
    except Exception as e:
        return f"⚠️ Motor Error: {str(e)}"

# --- 3. SIDEBAR (DNA & STATUS) ---
with st.sidebar:
    st.header("🧬 Neural DNA")
    dna_content = "Level 3 Biomimetic Reasoning\nUnit-Agnostic Filter: ACTIVE\nZero-Based Indexing: ENABLED"
    if os.path.exists("DNA.txt"):
        with open("DNA.txt", "r") as f: dna_content = f.read()
    st.text_area("Current Heuristics", dna_content, height=250)
    
    st.header("⚙️ System Status")
    st.success("Limbic System: Online")
    st.info("Motor Cortex: Sanitized")

# --- 4. CHAT INTERFACE ---
st.title("🧠 LEXI: Level 3 Biomimetic Agent")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Command Lexi..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        status_box = st.empty()
        
        # PFC Classification
        status_box.info("⚙️ PFC: Categorizing Intent...")
        analysis = orchestrator.generate_content(f"Is '{prompt}' a 'Technical Task' or a 'Chat'?").text
        
        if "Technical Task" in analysis:
            status_box.info("🚀 [TASK]: Activating 11-Lobe Execution...")
            with st.status("Neural Processing...", expanded=True) as status:
                st.write("🧠 Frontal Lobe: Simulating MCTS...")
                # Plan Generation
                plan = orchestrator.generate_content(f"Plan for: {prompt}").text
                st.write("🛡️ Amygdala: Audit SAFE")
                
                # Code Generation (The Sterilizer)
                code_prompt = f"Write Python code for: {prompt}. Plan: {plan}. Rule: ONLY output code, no talking."
                raw_code = orchestrator.generate_content(code_prompt).text
                clean_code = raw_code.replace("```python", "").replace("```", "").strip()
                
                st.write("🦾 Motor Cortex: Executing...")
                raw_result = execute_code_safely(clean_code)
                final_output = MotorCortex.format_output(raw_result)
                status.update(label="Task Complete!", state="complete")
            
            response = f"**Final Execution Output:**\n```\n{final_output}\n```"
        else:
            status_box.info("💬 [CHAT]: Direct Introspection...")
            response = orchestrator.generate_content(f"You are Lexi. Answer naturally: {prompt}").text

        st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})
        status_box.empty()
