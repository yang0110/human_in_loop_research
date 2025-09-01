import streamlit as st
import os
import time
import io

# --- Configuration ---
ROOT_DIR = "."  # Start from the current directory
ALLOWED_EXTENSIONS = ['.md', '.py', '.txt', '.csv']

# --- Placeholder Functions (remain the same) ---
def parse_pdf(file_bytes): st.warning("PDF parsing is simulated."); return "Simulated PDF text."
def parse_pptx(file_bytes): st.warning("PPTX parsing is simulated."); return "Simulated PPTX text."
def parse_image(file_bytes): st.warning("Image parsing is simulated."); return "Simulated image description."
def scrape_url_to_markdown(url): st.warning("URL scraping is simulated."); time.sleep(2); return f"# Scraped Content from {url}\n\nThis is markdown content."

# --- Core Logic Functions ---
def call_llm(prompt, context=""):
    # (This function remains the same)
    full_prompt = f"Context:\n{context}\n\nPrompt:\n{prompt}"
    print(f"--- Calling Simulated LLM (prompt: {full_prompt[:150]}...)")
    time.sleep(2)
    if "summarize" in prompt.lower():
        summary = " ".join(context.split()[:50]) + "..."
        return f"This document appears to be about: {summary}"
    else:
        return f"Based on the document, the answer to your question ''{prompt}'' is likely related to the main topics discussed."

def handle_file_select(file_path):
    """Callback function to set the active file in session state."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        st.session_state.active_file_content = content
        st.session_state.active_file_name = file_path
        st.session_state.messages = []  # Clear chat on new file
    except Exception as e:
        st.error(f"Error reading file: {e}")
        st.session_state.active_file_content = None
        st.session_state.active_file_name = None

def display_interactive_tree(directory):
    """Recursively displays an interactive file tree."""
    for item in sorted(os.listdir(directory)):
        path = os.path.join(directory, item)
        if item.startswith('.'): continue
        if os.path.isdir(path):
            with st.expander(f"📁 {item}"):
                display_interactive_tree(path)
        elif os.path.isfile(path) and any(item.endswith(ext) for ext in ALLOWED_EXTENSIONS):
            st.button(f"📄 {item}", on_click=handle_file_select, args=[path], key=path, use_container_width=True)

# --- Streamlit App Initialization ---
st.set_page_config(layout="wide")

if "messages" not in st.session_state: st.session_state.messages = []
if "active_file_content" not in st.session_state: st.session_state.active_file_content = None
if "active_file_name" not in st.session_state: st.session_state.active_file_name = None

# --- Two-Column Layout ---
left_col, right_col = st.columns([1, 2])

# --- Left Column: Title and File Explorer ---
with left_col:
    st.title("📄 Interactive Content Analyzer")
    st.markdown("### Local File Explorer")
    display_interactive_tree(ROOT_DIR)

# --- Right Column: Inputs and Chat ---
with right_col:
    # --- URL Input ---
    st.header("Analyze Web URL")
    url_input = st.text_input("Enter URL")
    if st.button("Analyze URL"):
        if url_input and url_input.startswith('http'):
            with st.spinner("Scraping URL..."):
                content = scrape_url_to_markdown(url_input)
                st.session_state.active_file_content = content
                st.session_state.active_file_name = url_input
                st.session_state.messages = []
        else:
            st.warning("Please enter a valid URL.")

    # --- File Uploader ---
    st.header("Upload a File")
    uploaded_file = st.file_uploader("Upload a file", type=['md', 'txt', 'pdf', 'pptx', 'csv', 'png', 'jpg', 'jpeg'], label_visibility="collapsed")
    if uploaded_file is not None:
        with st.spinner("Processing uploaded file..."):
            file_bytes = uploaded_file.getvalue()
            file_extension = os.path.splitext(uploaded_file.name)[1].lower()
            content = ""
            if file_extension in [".txt", ".md", ".csv"]:
                content = file_bytes.decode('utf-8')
            elif file_extension == ".pdf": content = parse_pdf(file_bytes)
            elif file_extension == ".pptx": content = parse_pptx(file_bytes)
            elif file_extension in [".png", ".jpg", ".jpeg"]:
                st.image(uploaded_file)
                content = parse_image(file_bytes)
            
            st.session_state.active_file_content = content
            st.session_state.active_file_name = uploaded_file.name
            st.session_state.messages = []

    st.markdown("---    ")

    # --- Chat Interface ---
    st.header("Chat About Active Content")
    if st.session_state.active_file_name:
        st.info(f"Currently analyzing: **`{st.session_state.active_file_name}`**")
        with st.expander("View Source Content"):
            # Use st.code for a scrollable, formatted view of the content
            st.code(st.session_state.active_file_content, language="text")

        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Chat input
        if prompt := st.chat_input("Ask a question about the content..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                with st.spinner("🤔 Thinking..."):
                    response = call_llm(prompt, context=st.session_state.active_file_content)
                    st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})
    else:
        st.info("Please select a local file on the left, or provide a file or URL above to begin.")