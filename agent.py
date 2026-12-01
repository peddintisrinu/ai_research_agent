import os
import requests

from bs4 import BeautifulSoup
from dotenv import load_dotenv
from urllib.parse import urlparse

from typing import TypedDict, List

from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings
)

from langchain_community.vectorstores import FAISS

from langgraph.graph import StateGraph, END


# =====================================
# CONFIGURATION
# =====================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "Gemini API key is missing. Add GEMINI_API_KEY to your .env file."
    )

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

EMBEDDING_MODEL = os.getenv(
    "GEMINI_EMBEDDING_MODEL",
    "gemini-embedding-001"
)

if not API_KEY:
    raise ValueError(
        "GOOGLE_API_KEY is missing. Add it to your .env file."
    )


# =====================================
# INITIALIZE MODELS
# =====================================

llm = ChatGoogleGenerativeAI(
    model=MODEL_NAME,
    google_api_key=API_KEY,
    temperature=0.2
)

embeddings = GoogleGenerativeAIEmbeddings(
    model=EMBEDDING_MODEL,
    google_api_key=API_KEY
)


# =====================================
# WEBSITE EXTRACTION
# =====================================

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; WebMindAI/1.0)"
}


def validate_url(url):

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("URL must start with http:// or https://")

    if not parsed.hostname:
        raise ValueError("Please enter a valid website URL.")

    # Avoid local and private network addresses.
    host = parsed.hostname.lower()

    if (
        host == "localhost"
        or host.endswith(".localhost")
        or host.endswith(".local")
    ):
        raise ValueError("Local websites are not supported.")

    return url


def analyze_website(url):

    url = validate_url(url)

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=20
    )

    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "")

    if "text/html" not in content_type.lower():
        raise ValueError("The URL does not return an HTML webpage.")

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    # Remove unnecessary elements.
    for tag in soup([
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "noscript",
        "iframe",
        "svg"
    ]):
        tag.decompose()

    title = (
        soup.title.get_text(strip=True)
        if soup.title
        else "Website"
    )

    description_tag = soup.find(
        "meta",
        attrs={"name": "description"}
    )

    description = (
        description_tag.get("content", "")
        if description_tag
        else ""
    )

    main_content = (
        soup.find("main")
        or soup.find("article")
        or soup.body
        or soup
    )

    text = main_content.get_text(
        separator=" ",
        strip=True
    )

    if len(text) < 100:
        raise ValueError(
            "Not enough readable content found on this webpage. "
            "The website may require JavaScript or block automated access."
        )

    return {
        "title": title,
        "description": description,
        "content": text[:50000],
        "url": url
    }


# =====================================
# DOCUMENT PROCESSING
# =====================================

def create_vector_store(website_data):

    document = Document(
        page_content=website_data["content"],
        metadata={
            "source": website_data["url"],
            "title": website_data["title"]
        }
    )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_documents([document])

    if not chunks:
        raise ValueError("Could not create document chunks.")

    vector_store = FAISS.from_documents(
        chunks,
        embeddings
    )

    return vector_store, len(chunks)


# =====================================
# LANGGRAPH STATE
# =====================================

class AgentState(TypedDict):

    question: str
    history: str
    context: str
    answer: str
    sources: List[str]


# =====================================
# RETRIEVAL NODE
# =====================================

def retrieve_node(state: AgentState):

    vector_store = current_vector_store["store"]

    documents = vector_store.similarity_search(
        state["question"],
        k=4
    )

    context = "\n\n".join(
        doc.page_content
        for doc in documents
    )

    sources = list({
        doc.metadata.get("source", "")
        for doc in documents
    })

    return {
        "context": context,
        "sources": sources
    }


# =====================================
# ANSWER NODE
# =====================================

def answer_node(state: AgentState):

    prompt = ChatPromptTemplate.from_template("""
You are WebMind AI, an intelligent website analysis assistant.

Answer the user's question using the website context.

Rules:
1. Use the supplied website context as your primary source.
2. Do not invent website information.
3. If the answer is not present in the context, clearly say so.
4. Give clear, structured and useful answers.
5. Use chat history when relevant.

WEBSITE CONTEXT:
{context}

CHAT HISTORY:
{history}

USER QUESTION:
{question}

ANSWER:
""")

    chain = prompt | llm

    response = chain.invoke({
        "context": state["context"],
        "history": state["history"],
        "question": state["question"]
    })

    # Extract clean text from Gemini response.
    if isinstance(response.content, str):

        answer = response.content

    elif isinstance(response.content, list):

        answer = "\n".join(
            block.get("text", "")
            for block in response.content
            if isinstance(block, dict)
            and block.get("type") == "text"
        )

    else:

        answer = str(response.content)

    return {
        "answer": answer or "I couldn't generate an answer."
    }


# =====================================
# BUILD LANGGRAPH
# =====================================

workflow = StateGraph(AgentState)

workflow.add_node(
    "retrieve",
    retrieve_node
)

workflow.add_node(
    "answer",
    answer_node
)

workflow.set_entry_point("retrieve")

workflow.add_edge(
    "retrieve",
    "answer"
)

workflow.add_edge(
    "answer",
    END
)

agent = workflow.compile()


# =====================================
# GLOBAL VECTOR STORE
# =====================================

current_vector_store = {
    "store": None
}


def index_website(url):

    website_data = analyze_website(url)

    vector_store, chunk_count = create_vector_store(
        website_data
    )

    current_vector_store["store"] = vector_store

    return website_data, chunk_count


# =====================================
# ASK QUESTION
# =====================================

def ask_question(question, history=""):

    if current_vector_store["store"] is None:
        raise ValueError(
            "Please analyze a website before asking questions."
        )

    result = agent.invoke({
        "question": question,
        "history": history,
        "context": "",
        "answer": "",
        "sources": []
    })

    return result["answer"], result["sources"]