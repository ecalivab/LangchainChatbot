import json
import os

# ================================
# LangChain Imports
# ================================
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter
from langchain_community.vectorstores import FAISS
from langchain.tools import tool
from langchain.agents import create_agent
from langchain_core.documents import Document


# ==========================================================
# 1 LOAD API SPEC AS DOCUMENTS
# ==========================================================

# OLLAMA_BASE_URL = os.environ.get("OLLAMA_HOST", "http://localhost:11434")


def load_openapi_spec(file_path: str) -> list[Document]:
    """Convert an OpenAPI JSON spec into searchable Documents."""
    with open(file_path, encoding="utf8") as f:
        spec = json.load(f)

    docs = []
    for path, methods in spec.get("paths", {}).items():
        for method, details in methods.items():
            if not isinstance(details, dict):
                continue

            summary = details.get("summary", "")
            description = details.get("description", "")
            parameters = details.get("parameters", [])
            request_body = details.get("requestBody", {})
            responses = details.get("responses", {})

            content = f"## API Endpoint: {method.upper()} {path}\n"
            if summary:
                content += f"Summary: {summary}\n"
            if description:
                content += f"Description: {description}\n"
            if parameters:
                content += "Parameters:\n"
                for param in parameters:
                    required = " (required)" if param.get("required") else ""
                    content += f"  - {param.get('name')} ({param.get('in', '')}){required}: {param.get('description', '')}\n"
            if request_body:
                content += f"Request Body: {json.dumps(request_body, indent=2)}\n"
            if responses:
                content += "Responses:\n"
                for status, resp in responses.items():
                    resp_desc = (
                        resp.get("description", "") if isinstance(resp, dict) else resp
                    )
                    content += f"  - {status}: {resp_desc}\n"

            docs.append(
                Document(
                    page_content=content,
                    metadata={
                        "source": file_path,
                        "endpoint": f"{method.upper()} {path}",
                    },
                )
            )
    return docs


# ==========================================================
# 2 BUILD Vector Store for FAQ + API docs RAG
# ==========================================================

with open("knowledge.md", "r") as f:
    markdown_text = f.read()

headers_to_split_on = [
    ("#", "Category"),
    ("##", "Question"),
]

markdown_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=headers_to_split_on,
    strip_headers=False,
)

faq_chunks = markdown_splitter.split_text(markdown_text)
api_chunks = load_openapi_spec("api_spec.json")
all_docs = faq_chunks + api_chunks

# embeddings = OllamaEmbeddings(model="nomic-embed-text", base_url=OLLAMA_BASE_URL)
embeddings = OllamaEmbeddings(model="nomic-embed-text")
vectorstore = FAISS.from_documents(all_docs, embeddings)
retriever = vectorstore.as_retriever()

print("Indexing document in vector store completed!")


def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


# ==========================================================
# 3 DEFINE TOOLS
# ==========================================================


@tool
def search_knowledge_base(query: str) -> str:
    """Search the FAQ and API documentation. Use this for any question about
    the TaskFlow platform, how to use it, task management, projects,
    priorities, team members, and API endpoint usage."""
    docs = retriever.invoke(query)
    return format_docs(docs)


# ---- Future tools go here ----
# @tool
# def create_task(config: str) -> str:
#     """Create a new task via the TaskFlow API."""
#     ...
#
# @tool
# def check_task_status(task_id: str) -> str:
#     """Check the status of a task."""
#     ...

# ==========================================================
# 4 BUILD AGENT
# ==========================================================

# llm = ChatOllama(model="llama3.1", temperature=0.5, base_url=OLLAMA_BASE_URL)
llm = ChatOllama(model="llama3.1", temperature=0.5)

prompt = """You are a helpful assistant for the TaskFlow task management platform.

Use the search_knowledge_base tool to answer questions about:
- FAQ and documentation
- How to use the platform (tasks, projects, tags, members)
- API endpoint usage, parameters, and responses

For general productivity or project management questions (e.g., what is a
Kanban board, agile methodology, time management tips, etc.),
you may answer directly using your own knowledge without using a tool.

When a question mixes both (e.g., "what priorities can I set on TaskFlow
tasks?"), use the tool first to get the TaskFlow-specific data,
then enrich your answer with your general knowledge.

Do not make up TaskFlow-specific information — always use the tool for that."""

tools = [search_knowledge_base]

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=prompt,
)

# ==========================================================
# 5 INTERACTIVE LOOP
# ==========================================================

while True:
    user_input = input("You: ")
    if user_input.lower() == "exit":
        break

    response = agent.invoke({"messages": [{"role": "user", "content": user_input}]})
    # Last message is the agent's final response
    print("Bot:", response["messages"][-1].content)
