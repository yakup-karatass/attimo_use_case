import os
from src.utils import setup_logger

logger = setup_logger()

# Artık vector_db objesini app.py'dan dinamik olarak alıyoruz
def retrieve_context(query, vector_db, top_k=5):
    if not vector_db:
        logger.warning("Vektör veritabanı boş.")
        return []
        
    try:
        results = vector_db.similarity_search(query, k=top_k)
        logger.info(f"{len(results)} adet bağlam bulundu.")
        return results
    except Exception as e:
        logger.error(f"Arama hatası: {e}")
        return []

def format_context_and_sources(retrieved_docs):
    context_text = ""
    sources = []
    for i, doc in enumerate(retrieved_docs):
        source_name = os.path.basename(doc.metadata.get('source', 'Bilinmeyen Kaynak'))
        context_text += f"\n--- Kaynak {i+1} ({source_name}) ---\n{doc.page_content}\n"
        if source_name not in sources:
            sources.append(source_name)
    return context_text, sources