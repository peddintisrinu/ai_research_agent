import streamlit as st

from agent import index_website, ask_question


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="WebMind AI",
    page_icon="🌐",
    layout="wide"
)


# =====================================
# CSS
# =====================================

st.markdown("""
<style>

.stApp {
    background-color: #f5f7fb;
}

.main-title {
    text-align: center;
    font-size: 42px;
    font-weight: 800;
    color: #2563eb;
}

.subtitle {
    text-align: center;
    font-size: 17px;
    color: #64748b;
}

.stButton button {
    border-radius: 10px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


# =====================================
# SESSION STATE
# =====================================

if "website_analyzed" not in st.session_state:
    st.session_state.website_analyzed = False

if "website_data" not in st.session_state:
    st.session_state.website_data = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "vector_store_ready" not in st.session_state:
    st.session_state.vector_store_ready = False


# =====================================
# SIDEBAR
# =====================================

with st.sidebar:

    st.title("🌐 WebMind AI")

    st.write("Website Analysis Agent")

    st.divider()

    st.subheader("Features")

    st.write("🔍 Website Analysis")
    st.write("📚 RAG-based Retrieval")
    st.write("🧠 LangChain")
    st.write("🔗 LangGraph")
    st.write("🤖 Gemini AI")

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):

        st.session_state.chat_history = []

        st.rerun()

    if st.button("🔄 Reset Website", use_container_width=True):

        st.session_state.website_analyzed = False
        st.session_state.website_data = None
        st.session_state.vector_store_ready = False
        st.session_state.chat_history = []

        st.rerun()


# =====================================
# HEADER
# =====================================

st.markdown(
    '<div class="main-title">🌐 WebMind AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your Intelligent Website Analysis Assistant'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# =====================================
# WEBSITE INPUT
# =====================================

st.header("🔍 Analyze a Website")

url = st.text_input(
    "Enter Website URL",
    placeholder="https://example.com"
)

if st.button(
    "🚀 Analyze Website",
    use_container_width=True
):

    if not url.strip():

        st.warning("Please enter a website URL.")

    else:

        st.session_state.website_analyzed = False
        st.session_state.website_data = None
        st.session_state.vector_store_ready = False
        st.session_state.chat_history = []

        try:

            with st.spinner(
                "Analyzing website and building knowledge base..."
            ):

                website_data, chunk_count = index_website(
                    url.strip()
                )

            st.session_state.website_data = website_data
            st.session_state.website_analyzed = True
            st.session_state.vector_store_ready = True

            st.success("Website analyzed successfully!")

            st.rerun()

        except Exception as error:

            st.error(f"Website analysis failed: {error}")


# =====================================
# WEBSITE DETAILS
# =====================================

if st.session_state.website_analyzed:

    website = st.session_state.website_data

    st.divider()

    st.header("📄 Website Analysis Results")

    st.subheader(website["title"])

    st.write("**Website:**", website["url"])

    if website["description"]:
        st.write("**Description:**", website["description"])

    st.write(
        f"**Extracted Content:** {len(website['content'])} characters"
    )

    with st.expander("View Extracted Website Content"):

        st.write(website["content"][:10000])

    st.success("Knowledge base is ready. You can now ask questions.")


# =====================================
# CHAT SECTION
# =====================================

if st.session_state.website_analyzed:

    st.divider()

    st.header("💬 Ask Questions About This Website")

    # Display chat history.
    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    question = st.chat_input(
        "Ask something about the analyzed website..."
    )

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        # Prepare previous conversation history.
        history = "\n".join(
            f"{message['role']}: {message['content']}"
            for message in st.session_state.chat_history[:-1]
        )

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:

                    answer, sources = ask_question(
                        question,
                        history
                    )

                    st.markdown(answer)

                    if sources:

                        with st.expander("📚 Sources"):

                            for source in sources:
                                st.write(source)

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as error:

                    st.error(f"Error: {error}")


# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "WebMind AI | Built with Python, LangChain, LangGraph, RAG and Gemini"
)