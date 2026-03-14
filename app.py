import streamlit as st
import tempfile
import os
import streamlit.components.v1 as components
from rag_engine import RAGEngine
from graph_builder import GraphBuilder
from voice_handler import VoiceHandler
from automation import Automator
from dotenv import load_dotenv

# Load env variables
load_dotenv()

# Streamlit Cloud Secret Fallback
def get_secret(key, default):
    return st.secrets.get(key, os.environ.get(key, default))

# Ensure environment variables are set for sub-modules
if "OLLAMA_BASE_URL" not in os.environ and "OLLAMA_BASE_URL" in st.secrets:
    os.environ["OLLAMA_BASE_URL"] = st.secrets["OLLAMA_BASE_URL"]
if "N8N_WEBHOOK_URL" not in os.environ and "N8N_WEBHOOK_URL" in st.secrets:
    os.environ["N8N_WEBHOOK_URL"] = st.secrets["N8N_WEBHOOK_URL"]

st.set_page_config(layout="wide", page_title="ResearchLens AI")

st.title("ResearchLens AI Assistant")
st.markdown("Your local agentic AI for literature review. Uses locally hosted LLaMA 3, ChromaDB, and Whisper.")

# Initialize components with caching to prevent reloading
@st.cache_resource
def load_rag():
    return RAGEngine()

@st.cache_resource
def load_voice():
    return VoiceHandler()

rag_engine = load_rag()
voice_handler = load_voice()
graph_builder = GraphBuilder()
automator = Automator()

with st.sidebar:
    st.header("1. Upload PDFs")
    uploaded_files = st.file_uploader("Upload research PDFs", type=["pdf"], accept_multiple_files=True)
    if st.button("Index Documents"):
        if uploaded_files:
            with st.spinner("Processing and Indexing documents..."):
                total_chunks = 0
                for file in uploaded_files:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tf:
                        tf.write(file.read())
                        temp_path = tf.name
                    
                    chunks_added = rag_engine.ingest_pdf(temp_path)
                    total_chunks += chunks_added
                    os.remove(temp_path)
                    
                st.success(f"Indexed successfully! Added {total_chunks} chunks to ChromaDB.")
        else:
            st.error("Please upload at least one PDF.")

st.header("2. Ask Questions")

input_type = st.radio("Input Method", ("Text", "Voice Upload"))

query_text = ""
if input_type == "Text":
    query_text = st.text_input("Enter your question related to the uploaded papers:")
else:
    voice_file = st.file_uploader("Upload Voice Query (.wav, .mp3, .m4a)", type=["wav", "mp3", "m4a"])
    if voice_file and st.button("Process Voice"):
        with st.spinner("Transcribing..."):
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(voice_file.name)[1]) as tf:
                tf.write(voice_file.read())
                temp_audio_path = tf.name
                
            res = voice_handler.process_voice_to_text(temp_audio_path)
            st.info(f"Original Text: {res['original_text']}")
            query_text = res['translated_english']
            st.success(f"Translated query: {query_text}")
            os.remove(temp_audio_path)

user_email = st.text_input("Provide Email for n8n summary automation (optional)")

# Using a generic submit button for query execution
if st.button("Generate Answer"):
    if not query_text.strip():
        st.warning("Please provide a query.")
    else:
        with st.spinner("Retrieving contexts and generating answer..."):
            result = rag_engine.query(query_text)
            
            st.markdown("### Assistant Answer")
            st.markdown(result["answer"])
            
            with st.expander("View Retrieved Context Chunks"):
                for i, chunk in enumerate(result["context_chunks"]):
                    st.markdown(f"**Chunk {i+1}**")
                    st.text(chunk)
                    
            st.markdown("### Knowledge Graph")
            # Build and display Pyvis Graph
            html_string = graph_builder.build_graph(result["context_chunks"], query_text)
            components.html(html_string, height=450)
            
            # Webhook automation
            if user_email:
                with st.spinner("Sending email via n8n..."):
                    success = automator.send_email_summary(user_email, query_text, result["answer"])
                    if success:
                        st.success("Summary email queued to n8n successfully.")
                    else:
                        st.error("Automated email failed. Check n8n configuration.")
