from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import TextLoader
from langchain_community.embeddings import HuggingFaceEmbeddings


load_dotenv()

def rag_agent(query: str) -> str:
    # Load doctor data
    loader = TextLoader("data/doctors.txt")
    documents = loader.load()

    # Create embeddings (FREE, local)
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    # Store embeddings in FAISS
    vector_store = FAISS.from_documents(documents, embeddings)

    # Groq LLM (FREE)
    llm = ChatGroq(model="llama-3.1-8b-instant")


    # Retrieve relevant documents
    docs = vector_store.similarity_search(query, k=2)
    context = "\n".join([doc.page_content for doc in docs])

    prompt = f"""
You are a helpful medical assistant.
Answer the user's question using ONLY the information below.

Information:
{context}

Question:
{query}
"""

    response = llm.invoke(prompt)
    return response.content
