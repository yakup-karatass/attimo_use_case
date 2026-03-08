import tempfile
import os
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from src.utils import setup_logger

logger = setup_logger()

# chroma storage path
CHROMA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "chroma")


def save_uploaded_file(uploaded_file):
    """Save uploaded file to a temp dir, return path."""
    try:
        temp_dir = tempfile.mkdtemp()
        file_path = os.path.join(temp_dir, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        return file_path
    except Exception as e:
        logger.error(f"Error saving file: {e}")
        return None


def load_document(file_path):
    """Load document from file path based on extension."""
    ext = os.path.splitext(file_path)[1].lower()
    try:
        if ext == ".pdf":
            loader = PyPDFLoader(file_path)
        elif ext in [".txt", ".md"]:
            loader = TextLoader(file_path, encoding="utf-8")
        else:
            return None
        return loader.load()
    except Exception as e:
        logger.error(f"Error reading document: {e}")
        return None


def get_embedding_model():
    """Return the HuggingFace embedding model."""
    return HuggingFaceEmbeddings(model_name="paraphrase-multilingual-MiniLM-L12-v2")


def process_and_ingest(uploaded_file, collection_name):
    """Process uploaded file and store chunks in ChromaDB. Returns (success, msg, vector_db)."""
    logger.info(f"Processing document into collection: {collection_name}")
    file_path = save_uploaded_file(uploaded_file)
    if not file_path:
        return False, "File could not be saved.", None

    documents = load_document(file_path)
    if not documents:
        return False, "File could not be read.", None

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_documents(documents)

    try:
        embeddings = get_embedding_model()
        os.makedirs(CHROMA_DIR, exist_ok=True)
        vector_db = Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            persist_directory=CHROMA_DIR,
            collection_name=collection_name
        )
        return True, f"'{uploaded_file.name}' processed successfully!", vector_db
    except Exception as e:
        logger.error(f"Error creating vector database: {e}")
        return False, f"Error: {e}", None


def load_existing_collection(collection_name):
    """Load an existing ChromaDB collection from disk, returns None on failure."""
    try:
        embeddings = get_embedding_model()
        vector_db = Chroma(
            persist_directory=CHROMA_DIR,
            embedding_function=embeddings,
            collection_name=collection_name
        )
        # check if collection is empty
        if vector_db._collection.count() == 0:
            logger.warning(f"Collection '{collection_name}' is empty.")
            return None
        logger.info(f"Loaded collection '{collection_name}' with {vector_db._collection.count()} chunks.")
        return vector_db
    except Exception as e:
        logger.error(f"Error loading collection '{collection_name}': {e}")
        return None