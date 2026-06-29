# GenAI Knowledge Assistant using Flask + Chroma VectorDB

A complete Retrieval-Augmented Generation (RAG) application built with Flask, ChromaDB, and LLM integration.

## 📋 Overview

This project demonstrates a full RAG pipeline:
1. **User Input**: Submit questions via a web interface
2. **Embeddings**: Convert questions to vector embeddings using SentenceTransformer
3. **Retrieval**: Search ChromaDB for semantically similar knowledge chunks
4. **Generation**: Use Claude LLM with retrieved context to generate answers
5. **Display**: Show question, retrieved context, similarity scores, and LLM response

## 🏗️ Architecture

```
User Browser
    ↓
Flask Web App
    ├─ Convert question → embedding (SentenceTransformer)
    ├─ Search ChromaDB for relevant chunks
    ├─ Prepare prompt with context
    └─ Call Claude API
    ↓
Display: Question + Context + Similarity + Answer
```

## 📁 Project Structure

```
genai-flask-chroma-assistant/
├── app.py                    # Flask backend + RAG logic
├── requirements.txt          # Dependencies
├── .env                      # Configuration (API keys, endpoints)
├── README.md                 # This file
├── templates/
│   └── index.html           # Web interface
├── static/
│   └── style.css            # Styling
└── chroma_db/               # Persistent ChromaDB storage (auto-created)
```

## 🚀 Quick Start

### 1. Create Virtual Environment
```bash
cd genai-flask-chroma-assistant
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Keys
Edit `.env` file with your Anthropic API credentials:
```
ANTHROPIC_API_KEY=sk-ant-xxx
LLM_ENDPOINT=https://api.anthropic.com/v1/messages
LLM_MODEL=claude-opus-4-8
```

### 4. Run the Application
```bash
python app.py
```

The app will start on `http://localhost:5000`

## 🎯 Key Features

### 1. **ChromaDB Integration**
- **10 pre-loaded knowledge chunks** about GenAI, LLMs, embeddings, RAG, transformers, prompt engineering, semantic search, vector databases, GenAI applications, and API error handling
- **Persistent storage** in `chroma_db/` directory
- **Semantic similarity search** using cosine distance
- **Metadata support** for tracking document titles

### 2. **Embeddings with SentenceTransformer**
- Uses `all-MiniLM-L6-v2` model for efficient embeddings
- Converts both queries and documents into 384-dimensional vectors
- Enables semantic understanding beyond keyword matching

### 3. **LLM Integration**
- **Claude API integration** with proper headers and authentication
- **Error handling** for 401 (Unauthorized), 404 (Not Found), 429 (Rate Limited), 500 (Server Error)
- **Prompt engineering** with persona, context, task, and constraints
- **Timeout handling** for network resilience

### 4. **RAG Pipeline**
```
Query → Embedding → ChromaDB Search → Context Retrieval 
→ Prompt Construction → LLM Call → Answer Generation → Display
```

### 5. **Web Interface**
- Clean, responsive design
- Real-time loading spinner
- Retrieved context cards with similarity scores
- Error messages with debugging hints
- Sample questions for quick exploration
- Mobile-friendly layout

### 6. **Security**
- API keys loaded from `.env`, not hard-coded
- `.env` template provided (never commit real keys)
- Secure headers for LLM API calls

## 📊 Functional Requirements Met

✅ Users can submit questions from the browser
✅ Questions converted to embeddings using SentenceTransformer
✅ ChromaDB searches for relevant knowledge chunks
✅ Retrieved context passed to LLM API
✅ Display shows: question, context, similarity/distance, answer
✅ API key/endpoint/model loaded from .env
✅ No secrets hard-coded in Python
✅ Proper error handling (401, 404, 405, 429, 500)
✅ Prompt includes persona, context, task, constraints
✅ Full RAG pipeline with context retrieval before generation

## 🔧 How ChromaDB Helps in RAG Applications

**ChromaDB** is crucial for RAG systems because:

1. **Efficient Semantic Search**: Stores embeddings and performs vector similarity search in milliseconds, enabling fast retrieval of relevant context

2. **Persistent Knowledge Base**: Maintains a persistent database of domain-specific knowledge that can be queried at runtime without re-embedding documents

3. **Metadata Support**: Associates metadata (like document titles) with embeddings, making results more informative and traceable

4. **Scalability**: Handles large collections of documents efficiently using approximate nearest neighbor (ANN) algorithms

5. **Easy Integration**: Simple Python API makes it easy to integrate with Flask and other applications

6. **Flexibility**: Supports custom embedding models and similarity metrics (cosine, L2, inner product)

7. **Reduced Hallucinations**: By providing relevant, grounded context to the LLM, ChromaDB helps reduce hallucinations and improves answer accuracy

In this application, ChromaDB transforms the LLM from a pure generative model into a knowledge-grounded system that can provide answers based on specific training materials.

## 🧪 Testing the Application

### Health Check
```bash
curl http://localhost:5000/health
```

Response:
```json
{
  "status": "healthy",
  "chroma_docs": 10,
  "llm_configured": true
}
```

### Sample Questions to Try
1. "What is the role of embeddings in GenAI?"
2. "Explain how RAG works"
3. "What is a vector database and why is it important?"
4. "How do transformers enable LLMs?"
5. "What are the best practices for prompt engineering?"

## 📋 Evaluation Checklist

- [x] **Flask UI**: Users can submit questions and view answers
- [x] **ChromaDB**: Knowledge chunks stored and retrieved from vector database
- [x] **Embeddings**: SentenceTransformer generates query and document embeddings
- [x] **Retrieval**: Top relevant context selected using vector similarity
- [x] **LLM Integration**: Claude API called with proper headers and payload
- [x] **Security**: API keys loaded from .env, not hard-coded
- [x] **Prompt Engineering**: Includes persona, context, task, constraints
- [x] **Error Handling**: 401, 404, 429, 500 scenarios handled
- [x] **RAG Readiness**: Context retrieved before answer generation

## 🔐 Environment Variables

Create a `.env` file with:
```
ANTHROPIC_API_KEY=your_api_key_here
LLM_ENDPOINT=https://api.anthropic.com/v1/messages
LLM_MODEL=claude-opus-4-8
```

**Never commit `.env` to version control!**

## 📦 Dependencies

- **Flask 2.3.3**: Web framework
- **python-dotenv 1.0.0**: Load .env configuration
- **requests 2.31.0**: HTTP requests for LLM API
- **sentence-transformers 2.2.2**: Generate embeddings
- **chromadb 0.4.10**: Vector database
- **numpy 1.24.3**: Numerical operations

## 🐛 Troubleshooting

### "API Key not configured"
- Ensure `.env` file exists with valid `ANTHROPIC_API_KEY`
- Check file is in the project root directory

### "401 Unauthorized"
- Verify your Anthropic API key is correct
- Check it starts with `sk-ant-`

### "404 Not Found"
- Verify `LLM_ENDPOINT` and `LLM_MODEL` are correct
- Use `claude-opus-4-8` or `claude-sonnet-4-6`

### No retrieved context
- Check ChromaDB is initialized with data
- Verify embeddings are being generated correctly
- Check similarity threshold isn't too strict

### Slow response time
- First request initializes the embedding model (normal)
- Subsequent requests are faster
- Check network connectivity to Anthropic API

## 📚 Learning Resources

- ChromaDB Docs: https://docs.trychroma.com/
- Sentence Transformers: https://www.sbert.net/
- Anthropic API: https://docs.anthropic.com/
- Flask: https://flask.palletsprojects.com/

## 📝 License

This project is provided as-is for educational purposes.
