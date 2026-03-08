import os
from src.utils import setup_logger

logger = setup_logger()

def retrieve_context(query, vector_db, top_k=5):
    if not vector_db:
        logger.warning("Vector database is empty.")
        return []
        
    try:
        results = vector_db.similarity_search(query, k=top_k)
        logger.info(f"{len(results)} context found.")
        return results
    except Exception as e:
        logger.error(f"Search error: {e}")
        return []

def format_context_and_sources(retrieved_docs):
    context_text = ""
    sources = []
    for i, doc in enumerate(retrieved_docs):
        source_name = os.path.basename(doc.metadata.get('source', 'Unknown Source'))
        context_text += f"\n--- Source {i+1} ({source_name}) ---\n{doc.page_content}\n"
        if source_name not in sources:
            sources.append(source_name)
    return context_text, sources