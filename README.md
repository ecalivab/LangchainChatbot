# RAG Chatbot with LangChain & Ollama

A **Retrieval-Augmented Generation (RAG)** chatbot that answers questions about a platform by combining a knowledge base (FAQ + OpenAPI spec) with a local LLM — all running offline via [Ollama](https://ollama.com).

The project includes two implementations:

| File | Pattern | Description |
|---|---|---|
| `chatbot.py` | **LCEL Chain** | Simple RAG chain using LangChain Expression Language. Supports optional chat history. |
| `rag_chatbot.py` | **Agent + Tools** | Agent-based approach where the LLM decides when to search the knowledge base using tools. More extensible. |

## How It Works

```
User Question
      │
      ▼
┌─────────────┐     ┌──────────────────┐     ┌───────────┐
│  LLM Agent  │────▶│  search_knowledge │────▶│  FAISS    │
│  (llama3.1) │     │  _base tool       │     │  Vector   │
│             │◀────│                    │◀────│  Store    │
└─────────────┘     └──────────────────┘     └───────────┘
      │                                           ▲
      ▼                                           │
   Answer                                 knowledge.md
                                          api_spec.json
```

1. **Indexing** — On startup, `knowledge.md` (FAQ) and `api_spec.json` (OpenAPI spec) are chunked and embedded into a FAISS vector store using `nomic-embed-text`.
2. **Retrieval** — When the user asks a question, the agent invokes the `search_knowledge_base` tool, which performs a similarity search against the vector store.
3. **Generation** — The retrieved context is passed to `llama3.1`, which generates a grounded answer.

## Tech Stack

- **[LangChain](https://python.langchain.com/)** — orchestration (chains, agents, tools)
- **[Ollama](https://ollama.com)** — local LLM & embedding inference
- **[FAISS](https://github.com/facebookresearch/faiss)** — vector similarity search
- **llama3.1** — language model
- **nomic-embed-text** — embedding model

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) & Docker Compose **or**
- Python 3.12+ and [Ollama](https://ollama.com) installed locally

## Quick Start

### Option A — Docker (recommended)

Everything runs in containers — no local Python or Ollama install needed.

```bash
docker compose up --build
```

This will:
1. Start the Ollama server
2. Pull the required models (`llama3.1` and `nomic-embed-text`)
3. Index the knowledge base
4. Launch the interactive chatbot

Interact with the chatbot in the terminal:

```
You: How do I create a task?
Bot: To create a new task, navigate to your desired project...
```

Type `exit` to quit.

### Option B — Run Locally

1. **Install and start Ollama:**

   ```bash
   ollama serve
   ```

2. **Pull the required models:**

   ```bash
   ollama pull llama3.1
   ollama pull nomic-embed-text
   ```

3. **Install Python dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the chatbot:**

   ```bash
   # Agent pattern (recommended)
   python rag_chatbot.py

   # Or the simpler LCEL chain
   python chatbot.py
   ```

## Project Structure

```
├── rag_chatbot.py       # Agent-based RAG chatbot (main)
├── chatbot.py           # LCEL chain-based RAG chatbot (simpler alternative)
├── knowledge.md         # FAQ knowledge base (Markdown)
├── api_spec.json        # OpenAPI 3.1 spec (JSON)
├── requirements.txt     # Python dependencies
├── Dockerfile           # Container image for the chatbot
└── docker-compose.yml   # Multi-container setup (Ollama + chatbot)
```

## Customization

### Use Your Own Knowledge Base

Replace `knowledge.md` with your own Markdown FAQ. Use `#` and `##` headers to structure the content — the splitter uses these to create chunks.

### Use Your Own API Spec

Replace `api_spec.json` with any valid OpenAPI 3.x JSON spec. The loader extracts each endpoint as a separate document for the vector store.

### Swap Models

Change the model names in the Python files:

```python
# Embedding model
embeddings = OllamaEmbeddings(model="your-embedding-model")

# Language model
llm = ChatOllama(model="your-llm-model", temperature=0.5)
```

Make sure to also update `docker-compose.yml` if running with Docker.

## LCEL vs Agent Pattern

| Aspect | LCEL Chain (`chatbot.py`) | Agent (`rag_chatbot.py`) |
|---|---|---|
| Flow | Fixed pipeline: retrieve → prompt → LLM | LLM decides when/whether to use tools |
| Extensibility | Add steps manually to the chain | Add new `@tool` functions and the agent picks them up |
| Chat history | Supported (toggle `CHAT_HISTORY` flag) | Can be added via LangGraph checkpointing |
| Best for | Simple Q&A over documents | Multi-tool workflows, conditional logic |

## License

MIT
