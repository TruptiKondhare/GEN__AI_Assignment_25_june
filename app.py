import os
import json
import requests
from flask import Flask, render_template, request, jsonify
from sentence_transformers import SentenceTransformer
import chromadb
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

API_KEY = os.getenv('ANTHROPIC_API_KEY')
LLM_ENDPOINT = os.getenv('LLM_ENDPOINT')
LLM_MODEL = os.getenv('LLM_MODEL')

embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection_name = "genai_knowledge"

KNOWLEDGE_BASE = [
    {
        "title": "What are Embeddings?",
        "content": "Embeddings are numerical vector representations that capture semantic meaning of text. They convert words, sentences, or documents into high-dimensional vectors where similar meanings have similar vectors. Embeddings enable semantic search and are fundamental to RAG systems."
    },
    {
        "title": "What is an LLM?",
        "content": "A Large Language Model (LLM) is an AI system trained on vast amounts of text data to understand and generate human language. LLMs like GPT and Claude can perform various language tasks such as question answering, summarization, translation, and code generation."
    },
    {
        "title": "Understanding RAG",
        "content": "Retrieval-Augmented Generation (RAG) is a technique that combines document retrieval with LLM generation. It retrieves relevant context from a knowledge base first, then provides that context to the LLM to generate more accurate and informed responses."
    },
    {
        "title": "What is a Vector Database?",
        "content": "A vector database stores embeddings and enables fast similarity searches. ChromaDB, Pinecone, and Weaviate are examples. They allow retrieval of semantically similar documents based on vector distance, which is crucial for RAG pipelines."
    },
    {
        "title": "How do Transformers work?",
        "content": "Transformers are neural network architectures that use self-attention mechanisms to process sequences of tokens in parallel. They form the foundation of modern LLMs and enable them to understand relationships between words regardless of distance."
    },
    {
        "title": "Prompt Engineering Best Practices",
        "content": "Effective prompts include: clear task definition, persona specification, context provision, examples (few-shot), and constraints. Good prompt engineering can significantly improve LLM output quality and consistency."
    },
    {
        "title": "Semantic Search",
        "content": "Semantic search compares meaning rather than exact word matches. Using embeddings and vector similarity, semantic search retrieves documents relevant to the query's meaning, enabling better context retrieval in RAG systems."
    },
    {
        "title": "ChromaDB Features",
        "content": "ChromaDB is an open-source vector database that supports persistent storage, metadata filtering, and flexible embedding model support. It integrates easily with Python applications and is ideal for RAG applications."
    },
    {
        "title": "GenAI Applications",
        "content": "GenAI applications leverage LLMs for various use cases: customer support chatbots, content generation, code assistance, data analysis, summarization, and knowledge assistants. RAG enhances these applications with domain-specific knowledge."
    },
    {
        "title": "API Error Handling",
        "content": "Common API errors include 401 (Unauthorized - invalid key), 404 (Not Found - invalid endpoint), 429 (Rate Limited), and 500 (Server Error). Proper error handling ensures robust applications that degrade gracefully."
    }
]

def initialize_chroma():
    try:
        collection = chroma_client.get_collection(name=collection_name)
        existing_count = collection.count()
        if existing_count == 0:
            raise Exception("Collection empty, reinitializing")
        print(f"Using existing collection with {existing_count} documents")
        return collection
    except:
        print("Creating new ChromaDB collection with knowledge base...")
        collection = chroma_client.create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

        for idx, doc in enumerate(KNOWLEDGE_BASE):
            embedding = embedding_model.encode(doc["content"]).tolist()
            collection.add(
                ids=[f"doc_{idx}"],
                embeddings=[embedding],
                documents=[doc["content"]],
                metadatas=[{"title": doc["title"]}]
            )
        print(f"Loaded {len(KNOWLEDGE_BASE)} documents into ChromaDB")
        return collection

collection = initialize_chroma()

def retrieve_context(query, top_k=3):
    try:
        query_embedding = embedding_model.encode(query).tolist()
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )

        context_items = []
        if results and results["documents"] and len(results["documents"]) > 0:
            for doc, metadata, distance in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0]
            ):
                similarity = 1 - distance
                context_items.append({
                    "title": metadata.get("title", "Unknown"),
                    "content": doc,
                    "distance": round(distance, 4),
                    "similarity": round(similarity, 4)
                })
        return context_items
    except Exception as e:
        print(f"Error retrieving context: {e}")
        return []

def call_llm(user_question, context_items):
    if not API_KEY or API_KEY == "your_api_key_here":
        return {
            "success": False,
            "error": "API Key not configured. Please set ANTHROPIC_API_KEY in .env"
        }

    context_text = "\n".join([
        f"- {item['title']}: {item['content']}"
        for item in context_items
    ])

    prompt = f"""You are a helpful GenAI Knowledge Assistant designed to answer questions about AI, LLMs, embeddings, and related topics. Your answers should be beginner-friendly and clear.

RETRIEVED CONTEXT:
{context_text}

USER QUESTION:
{user_question}

Please provide a clear, beginner-friendly answer based on the retrieved context above. If the context is relevant, use it to enhance your answer."""

    headers = {
        "x-api-key": API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }

    payload = {
        "model": LLM_MODEL,
        "max_tokens": 1024,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }

    try:
        response = requests.post(LLM_ENDPOINT, json=payload, headers=headers, timeout=30)

        if response.status_code == 401:
            return {
                "success": False,
                "error": "401 Unauthorized - Invalid API key. Please check your ANTHROPIC_API_KEY in .env"
            }
        elif response.status_code == 404:
            return {
                "success": False,
                "error": "404 Not Found - Invalid endpoint or model name. Please verify LLM_ENDPOINT and LLM_MODEL in .env"
            }
        elif response.status_code == 429:
            return {
                "success": False,
                "error": "429 Rate Limited - Too many requests. Please try again later."
            }
        elif response.status_code == 500:
            return {
                "success": False,
                "error": "500 Server Error - The LLM service is temporarily unavailable."
            }
        elif response.status_code != 200:
            return {
                "success": False,
                "error": f"HTTP {response.status_code} - {response.text}"
            }

        result = response.json()
        answer = result.get("content", [{}])[0].get("text", "No response generated")
        return {
            "success": True,
            "answer": answer
        }
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "Request timeout - The LLM service took too long to respond."
        }
    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "error": "Connection error - Could not reach the LLM endpoint."
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Error calling LLM: {str(e)}"
        }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    try:
        data = request.json
        user_question = data.get('question', '').strip()

        if not user_question:
            return jsonify({
                "success": False,
                "error": "Question cannot be empty"
            }), 400

        context_items = retrieve_context(user_question, top_k=3)

        llm_response = call_llm(user_question, context_items)

        return jsonify({
            "success": llm_response.get("success", False),
            "question": user_question,
            "context": context_items,
            "answer": llm_response.get("answer"),
            "error": llm_response.get("error")
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "healthy",
        "chroma_docs": collection.count(),
        "llm_configured": API_KEY != "your_api_key_here"
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
