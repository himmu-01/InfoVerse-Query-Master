# Main Streamlit app for RAG Chat Application

import time
import streamlit as st
import os
import uuid
from backend.ingest import ingest_file
from backend.retriever import retrieve, generate_answer
from backend.reasoning import build_reasoning
from backend.pdf_export import save_chat
from utils.loaders import load_pdf, load_docx, load_txt
from backend.kg.graph import update_graph

from backend.services.chat_history import (
    save_message,
    load_chat
)

st.set_page_config(layout="wide")

# ---------------- SESSION STATE ----------------
if "files" not in st.session_state:
    st.session_state.files = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "chat_active" not in st.session_state:
    st.session_state.chat_active = False

if "all_chats" not in st.session_state:
    st.session_state.all_chats = {}

if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = str(uuid.uuid4())  # Unique ID for current chat

if "processing" not in st.session_state:
    st.session_state.processing = False

# ---------------- SIDEBAR ----------------
st.sidebar.title("InfoVerse Query Master")

# NEW CHAT
if st.sidebar.button("➕  New"):
    if st.session_state.chat_history:
        chat_id = f"chat_{len(st.session_state.all_chats)+1}"
        st.session_state.all_chats[chat_id] = st.session_state.chat_history

    st.session_state.chat_history = []
    st.session_state.current_chat_id = str(uuid.uuid4())
    st.session_state.chat_active = True
    st.rerun()

st.sidebar.markdown("---")

# HISTORY
st.sidebar.markdown("Recent Chats")

for chat_id in st.session_state.all_chats:
    if st.sidebar.button(chat_id):
        st.session_state.chat_history = st.session_state.all_chats[chat_id]
        st.session_state.current_chat_id = chat_id
        st.session_state.chat_active = True
        st.rerun()

st.sidebar.markdown("---")

# YOUR DATA
st.sidebar.markdown("RAG Data")

uploaded_files = st.sidebar.file_uploader(
    "Upload Files",
    accept_multiple_files=True
)

for file in uploaded_files:
    if file.name not in st.session_state.files:

        st.session_state.files.append(file.name)

        save_path = os.path.join("data/uploads", file.name)
        with open(save_path, "wb") as f:
            f.write(file.getbuffer())

        # Pause chat during document ingestion
        if st.session_state.chat_active:
            st.warning("⚠️ Updating knowledge base...")
            st.session_state.chat_active = False
            st.rerun()

        # Load file
        if file.name.endswith(".pdf"):
            text = load_pdf(save_path)
        elif file.name.endswith(".docx"):
            text = load_docx(save_path)
        else:
            text = load_txt(save_path)

        ingest_file(text, file.name)

st.sidebar.write(st.session_state.files)


# EXIT
st.sidebar.markdown("---")

if st.sidebar.button("🚪 Exit Session"):

    # SAVE CURRENT CHAT
    if st.session_state.chat_history:

        chat_id = (
            st.session_state.current_chat_id
        )

        st.session_state.all_chats[chat_id] = (
            st.session_state.chat_history
        )

    # CLEAR SESSION
    for key in list(st.session_state.keys()):
        del st.session_state[key]

    st.markdown("""
    # 👋 Session Ended

    The RAG application has been closed.

    Refresh the page to start again.
    """)

    st.stop()

# SAVE PDF
start_disabled = len(st.session_state.files) == 0
if st.button("💾 Save Chat as PDF", disabled=start_disabled):

    filename = (
        f"data/history/"
        f"{st.session_state.current_chat_id}.pdf"
    )

    save_chat(
        st.session_state.chat_history,
        filename
    )

    st.success(f"Chat saved to {filename}")

# ---------------- MAIN UI ----------------

# HOME PAGE
if not st.session_state.chat_active:

    st.title("Your Personal RAG Chatbot")

    st.markdown("""
    ### Instructions:
    1. Upload your documents (PDF, DOCX, TXT)
    2. Click **Start Querying**
    3. Ask questions based on your documents
    """)

    if len(st.session_state.files) == 0:
        st.info("📁 Upload documents to begin chatting.")

    start_disabled = len(st.session_state.files) == 0

    if st.button(
        "🚀 Start Querying",
        disabled=start_disabled
    ):
        st.session_state.chat_active = True
        st.rerun()


# CHAT MODE
else:

    col1, col2 = st.columns([8, 1])

    with col2:
        if st.button("❌ End Chat"):
            if st.session_state.chat_history:
                chat_id = f"chat_{len(st.session_state.all_chats)+1}"
                st.session_state.all_chats[chat_id] = st.session_state.chat_history

            st.session_state.chat_active = False
            st.session_state.chat_history = []
            st.rerun()

    st.title("💬 InfoVerse Chat")

    # Show history (ChatGPT style)
    for i, msg in enumerate(st.session_state.chat_history):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

            # Show reasoning ONLY for assistant messages
            if msg["role"] == "assistant" and "results" in msg:
                if st.button(f"🔍 Show reasoning", key=f"reason_{i}"):

                    reasoning = build_reasoning(msg["results"])

                    st.markdown("### 📌 Reasoning")

                    for r in reasoning:
                        st.markdown(f"""
                        ** File:** {r['file']}
                        ```
                        {r['chunk']}
                        ```
                        """)

    # Chat input
    user_input = st.chat_input("Ask your question...")

    if user_input and not st.session_state.processing:
        st.session_state.processing = True

        # User message
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input
        })

        # Save to SQLite
        save_message(
            st.session_state.current_chat_id,
            "user",
            user_input
        )

        with st.chat_message("user"):
            st.markdown(user_input)
        
        

        # RAG pipeline
        with st.spinner("Thinking..."):
            results = retrieve(user_input)

            response_stream = generate_answer(
                user_input,
                results['documents'][0]
            )

            full_response = ""

            with st.chat_message("assistant"):

                placeholder = st.empty()

                for chunk in response_stream:

                    time.sleep(0.05)  # Simulate streaming delay

                    token = chunk.choices[0].delta.content or ""

                    full_response += token

                    placeholder.markdown(full_response + "▌")  # Cursor effect  
        
                placeholder.markdown(full_response)  # Final response without cursor

        answer = full_response

        # UPDATE KNOWLEDGE GRAPH
        update_graph(user_input, answer)

        # Assistant message (store results for reasoning)
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer,
            "results": results
        })

        # Save to SQLite
        save_message(
            st.session_state.current_chat_id,
            "assistant",
            answer
        )

        with st.chat_message("assistant"):
            st.markdown(answer)
        
         # RESET PROCESSING FLAG
        st.session_state.processing = False

        st.rerun()


