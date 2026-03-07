import streamlit as st
from src.utils import apply_custom_styling, setup_logger
from src.ingestion import process_and_ingest, load_existing_collection
from src.retrieval import retrieve_context, format_context_and_sources
from src.llm import generate_answer
from src.database import (
    create_conversation,
    update_conversation_title,
    save_message,
    load_messages,
    list_conversations,
    delete_conversation,
    link_file_to_conversation,
    get_conversation_files,
)

logger = setup_logger()

# ─── Page Config ───
st.set_page_config(page_title="AI Knowledge Assistant", page_icon="🤖", layout="wide")
apply_custom_styling()

# ─── Session State ───
if "current_conversation_id" not in st.session_state:
    st.session_state.current_conversation_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "vector_db" not in st.session_state:
    st.session_state.vector_db = None
if "loaded_document" not in st.session_state:
    st.session_state.loaded_document = None
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0


def start_new_conversation():
    conv_id = create_conversation("New Chat")
    st.session_state.current_conversation_id = conv_id
    st.session_state.messages = []
    st.session_state.vector_db = None
    st.session_state.loaded_document = None
    st.session_state.uploader_key += 1


def switch_conversation(conv_id):
    st.session_state.current_conversation_id = conv_id
    st.session_state.messages = load_messages(conv_id)
    st.session_state.uploader_key += 1
    files = get_conversation_files(conv_id)
    if files:
        last_file = files[-1]
        vector_db = load_existing_collection(last_file["collection_name"])
        st.session_state.vector_db = vector_db
        st.session_state.loaded_document = last_file["file_name"]
    else:
        st.session_state.vector_db = None
        st.session_state.loaded_document = None


def auto_title(message, max_len=35):
    title = message.strip().replace("\n", " ")
    return title[:max_len] + "..." if len(title) > max_len else title


# ═══════════════════════════════════════
#  SIDEBAR
# ═══════════════════════════════════════
with st.sidebar:
    st.markdown("### 🤖 AI Knowledge Assistant")

    # ── New Chat ──
    if st.button("➕ New Chat", type="primary", use_container_width=True):
        start_new_conversation()
        st.rerun()

    st.divider()

    # ── Conversation List ──
    conversations = list_conversations()
    if conversations:
        st.caption("Your conversations")
        for conv in conversations:
            c1, c2 = st.columns([5, 1])
            is_active = st.session_state.current_conversation_id == conv["id"]
            with c1:
                if st.button(
                    conv["title"],
                    key=f"c_{conv['id']}",
                    type="primary" if is_active else "secondary",
                    use_container_width=True,
                ):
                    switch_conversation(conv["id"])
                    st.rerun()
            with c2:
                if st.button("🗑", key=f"d_{conv['id']}"):
                    delete_conversation(conv["id"])
                    if is_active:
                        st.session_state.current_conversation_id = None
                        st.session_state.messages = []
                        st.session_state.vector_db = None
                        st.session_state.loaded_document = None
                    st.rerun()

    st.divider()

    # ── Upload Document ──
    st.caption("Upload a document")
    uploaded_file = st.file_uploader(
        "Choose file", type=["pdf", "txt", "md"],
        label_visibility="collapsed",
        key=f"uploader_{st.session_state.uploader_key}",
    )

    if st.button("📥 Process Document", use_container_width=True):
        if not uploaded_file:
            st.toast("⚠️ Please select a file first.")
        elif st.session_state.current_conversation_id is None:
            st.toast("⚠️ Start a new chat first.")
        else:
            with st.spinner("Processing..."):
                conv_id = st.session_state.current_conversation_id
                col_name = f"conv_{conv_id.replace('-', '_')}"
                success, msg, vdb = process_and_ingest(uploaded_file, col_name)
                if success:
                    st.session_state.vector_db = vdb
                    st.session_state.loaded_document = uploaded_file.name
                    link_file_to_conversation(conv_id, uploaded_file.name, col_name)
                    st.toast(f"✅ {msg}")
                else:
                    st.toast(f"❌ {msg}")

    # ── Active Document Indicator ──
    if st.session_state.loaded_document:
        st.markdown(
            f'<div class="active-doc">📄 {st.session_state.loaded_document}</div>',
            unsafe_allow_html=True,
        )


# ═══════════════════════════════════════
#  MAIN CHAT AREA
# ═══════════════════════════════════════
if st.session_state.current_conversation_id is None:
    # ── Welcome state ──
    st.title("🤖 AI Knowledge Assistant")
    st.markdown(
        "Upload a document and ask questions about it.  \n"
        "Click **➕ New Chat** in the sidebar to begin."
    )
else:
    # ── Active document bar ──
    if st.session_state.loaded_document:
        st.markdown(
            f'<div class="active-doc" style="margin-bottom:0.8rem;">📄 {st.session_state.loaded_document}</div>',
            unsafe_allow_html=True,
        )

    # ── Chat history ──
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # ── Chat input ──
    if prompt := st.chat_input("Ask a question about your document..."):
        conv_id = st.session_state.current_conversation_id

        # Auto-title from first message
        if len(st.session_state.messages) == 0:
            update_conversation_title(conv_id, auto_title(prompt))

        # Show & save user message
        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})
        save_message(conv_id, "user", prompt)

        # Generate response
        with st.chat_message("assistant"):
            placeholder = st.empty()

            if st.session_state.vector_db is None:
                reply = "⚠️ Please upload a document first using the sidebar."
                placeholder.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
                save_message(conv_id, "assistant", reply)
            else:
                with st.spinner("Thinking..."):
                    docs = retrieve_context(prompt, st.session_state.vector_db, top_k=5)

                    if not docs:
                        reply = "Sorry, I couldn't find relevant content in the uploaded document."
                        placeholder.markdown(reply)
                        st.session_state.messages.append({"role": "assistant", "content": reply})
                        save_message(conv_id, "assistant", reply)
                    else:
                        ctx, sources = format_context_and_sources(docs)
                        history = "\n".join(
                            f"{m['role'].capitalize()}: {m['content']}"
                            for m in st.session_state.messages[-5:-1]
                        )
                        answer = generate_answer(ctx, prompt, chat_history=history)

                        # Display answer + source badges
                        badges = " ".join(f'<span class="source-badge">📎 {s}</span>' for s in sources)
                        placeholder.markdown(
                            f"{answer}\n\n{badges}",
                            unsafe_allow_html=True,
                        )

                        plain = f"{answer}\n\n**Sources:** {', '.join(sources)}"
                        st.session_state.messages.append({"role": "assistant", "content": plain})
                        save_message(conv_id, "assistant", plain)