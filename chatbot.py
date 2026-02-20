"""
This chatbot is built using the RAG (Retrieval-Augmented Generation) approach, which combines retrieval of relevant
information from a knowledge base with generation of responses using a language model.

LCEL (LangChain Expression Language) is a new feature in LangChain that allows you to create
complex chains using a simple expression language.
It provides a more intuitive way to build chains by allowing you to define the flow of data between components in a more natural way.

The agent pattern can be used but it shines when you have a more complex flow,
for example if you want to add a step that filters the retrieved documents before passing them to the prompt,
or if you want to add a step that formats the output of the LLM before returning it to the user.

And InMemory Vector Store would also had been a good option instead of FAISS.
If you want to use InMemoryVectorStore, you can replace the FAISS part with the following code:
from langchain_core.vectorstores import InMemoryVectorStore
vectorstore = InMemoryVectorStore.from_documents(chunks, embeddings)

"""

from langchain_text_splitters import MarkdownHeaderTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OllamaEmbeddings
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

CHAT_HISOTRY = False


# Is used so the LLM can see string instead of a raw python object
# [Document(page_content="## How can I log in to...", metadata={...}), Document(...)]
def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


# 1. Read the markdown file
with open("knowledge.md", "r") as f:
    markdown_text = f.read()

# 2. Split by markdown headers
headers_to_split_on = [
    ("#", "Category"),
    ("##", "Question"),
]

markdown_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=headers_to_split_on,
    strip_headers=False,
)

chunks = markdown_splitter.split_text(markdown_text)

# 3. Create embeddings and build a FAISS vector store
embeddings = OllamaEmbeddings(model="nomic-embed-text")

# FAISS (Facebook AI Similarity Search) is an open-source library developed by Meta (Facebook) for efficient similarity search and clustering of dense vectors.
vectorstore = FAISS.from_documents(chunks, embeddings)
retriever = vectorstore.as_retriever()
print("Indexing document in vector store completed!")

# 4. Create the LLM
llm = ChatOllama(model="llama3.1", temperature=0.7)


if CHAT_HISOTRY:
    # Prompt that includes chat history
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "Answer the question based only on the following context:\n\n{context}",
            ),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{question}"),
        ]
    )

    # Base chain
    base_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    # Chat history store (keyed by session_id)
    store = {}

    def get_session_history(session_id: str) -> InMemoryChatMessageHistory:
        if session_id not in store:
            store[session_id] = InMemoryChatMessageHistory()
        return store[session_id]

    # Wrap with message history
    rag_chain = RunnableWithMessageHistory(
        base_chain,
        get_session_history,
        input_messages_key="question",
        history_messages_key="chat_history",
    )

    print("Chat history enabled.")

else:
    # 5. Build the RAG chain
    prompt = ChatPromptTemplate.from_template(
        """Answer the question based only on the following context:

    {context}

    Question: {question}
    """
    )

    # "questions" match the placeholder from the prompt, and "context" is the output of the retriever and format_docs runnables.
    #  The output of the prompt is then passed to the llm, and the final output is parsed as a string.
    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

# 6. Interactive loop
user_input = ""
while user_input.lower() != "exit":
    user_input = input("Enter your query: ")
    if user_input.lower() == "exit":
        break

    if CHAT_HISOTRY:
        answer = rag_chain.invoke(
            user_input, config={"configurable": {"session_id": "default"}}
        )
    else:

        answer = rag_chain.invoke(user_input)
    print("Chatbot: " + answer)
