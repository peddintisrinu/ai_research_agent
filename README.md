# 🌐 WebMind AI – AI-Powered Website Analysis Agent

WebMind AI is an AI-powered website analysis agent that allows users to analyze websites and ask questions about their content using natural language.

It extracts website content, converts it into embeddings, stores the information in a FAISS vector database, and uses Retrieval-Augmented Generation (RAG) to generate relevant answers with the help of Google's Gemini AI.

## 🚀 Features

- **Website Analysis:** Extracts meaningful content from a given website URL.
- **AI-Powered Question Answering:** Ask questions about the analyzed website in natural language.
- **RAG Architecture:** Uses Retrieval-Augmented Generation to provide context-aware answers.
- **Vector Database:** Stores website content using FAISS for similarity-based retrieval.
- **Gemini Integration:** Uses Google's Gemini models to generate responses.
- **Interactive Interface:** Simple and user-friendly interface built with Streamlit.
- **Source Context:** Displays relevant retrieved website content used to answer questions.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | User interface |
| LangChain | LLM and RAG integration |
| LangGraph | AI agent workflow |
| Google Gemini | AI-powered responses |
| FAISS | Vector database |
| BeautifulSoup | Website content extraction |
| Requests | Fetching website content |
| Google Generative AI Embeddings | Text embeddings |

## 🧠 How It Works

1. **Enter Website URL:** The user provides a website URL.
2. **Extract Content:** BeautifulSoup extracts readable text from the website.
3. **Text Chunking:** The extracted content is divided into smaller chunks.
4. **Generate Embeddings:** Gemini embeddings convert text chunks into vector representations.
5. **Store Vectors:** FAISS stores the embeddings for efficient similarity search.
6. **Ask Questions:** The user asks questions about the analyzed website.
7. **Retrieve Context:** FAISS retrieves the most relevant content.
8. **Generate Answer:** Gemini generates an answer using the retrieved context.

## 📂 Project Structure

```text
WebMind-AI/
│
├── app.py              # Streamlit application
├── agent.py            # AI agent and RAG implementation
├── requirements.txt    # Project dependencies
├── .env                # API keys and model configuration
├── .gitignore          # Files excluded from Git
└── README.md           # Project documentation
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/WebMind-AI.git
```

### 2. Navigate to the Project Folder

```bash
cd WebMind-AI
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

Add your Gemini API key and model configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_supported_gemini_model
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
```

Get your API key from [Google AI Studio](https://aistudio.google.com/).

**Important:** Never upload your `.env` file or expose your API key on GitHub.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 💡 Example Use Case

1. Enter a website URL, such as a Python documentation page.
2. Click **Analyze Website**.
3. Wait for the website content to be extracted and indexed.
4. Ask questions such as:
   - What is Python?
   - What are the main features of Python?
   - Explain the topics covered on this website.
   - Summarize the website content.
5. WebMind AI retrieves relevant information and generates an answer.

## ⚠️ Limitations

- The current implementation primarily analyzes the content of a single webpage.
- Websites that require login or heavily depend on JavaScript may not be fully supported.
- The quality of answers depends on the content successfully extracted from the website.
- Gemini API usage may be subject to rate limits and model availability.

## 🔮 Future Improvements

- Support for multiple webpages and entire websites.
- PDF and document analysis.
- Web search integration.
- Persistent vector database storage.
- Conversation memory.
- Improved source citations.
- Support for additional AI models.

## 👨‍💻 Author

**Peddinti Srinu**

Computer Science and Engineering Student

Interested in Artificial Intelligence, Machine Learning, Python, and Web Development.

---

⭐ If you find this project interesting, consider giving it a star on GitHub!
