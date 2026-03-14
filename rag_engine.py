import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.llms import Ollama
from langchain_core.prompts import PromptTemplate
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain

class RAGEngine:
    def __init__(self, persist_directory="./chroma_db", ollama_base_url=None):
        self.persist_directory = persist_directory
        # Use HuggingFace embeddings for fast, local offline embeddings
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vector_store = None
        self.ollama_base_url = ollama_base_url or os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
        
        # Connect to local LLaMA via Ollama
        self.llm = Ollama(
            model="qwen2.5:0.5b",
            base_url=self.ollama_base_url
        )

    def ingest_pdf(self, pdf_path):
        """Loads a PDF, splits it into chunks, and stores them in ChromaDB."""
        loader = PyPDFLoader(pdf_path)
        documents = loader.load()
        
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = text_splitter.split_documents(documents)
        
        self.vector_store = Chroma.from_documents(
            documents=chunks,
            embedding=self.embeddings,
            persist_directory=self.persist_directory
        )
        return len(chunks)

    def query(self, user_query):
        """Queries the RAG pipeline. Retrieves top-5 chunks and generates an answer."""
        if not self.vector_store:
            # Try to load existing db
            self.vector_store = Chroma(
                persist_directory=self.persist_directory,
                embedding_function=self.embeddings
            )
            
        retriever = self.vector_store.as_retriever(search_kwargs={"k": 5})
        
        # Define the prompt focusing on citing sources and identifying gaps
        prompt_template = """
        You are a sophisticated AI research assistant. Use the following pieces of retrieved context to answer the question.
        If you don't know the answer, just say that you don't know. 
        
        Provide your answer with citations to the context where applicable.
        Additionally, identify and explicitly state any "Research Gaps" or areas not sufficiently covered by the context.
        
        Context:
        {context}
        
        Question:
        {input}
        
        Answer:
        """
        
        prompt = PromptTemplate.from_template(prompt_template)
        
        combine_docs_chain = create_stuff_documents_chain(self.llm, prompt)
        retrieval_chain = create_retrieval_chain(retriever, combine_docs_chain)
        
        result = retrieval_chain.invoke({"input": user_query})
        
        return {
            "answer": result["answer"],
            "context_chunks": [doc.page_content for doc in result["context"]]
        }
