import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from src.utils import setup_logger

logger = setup_logger()

def get_llm():
    load_dotenv() 
    api_key = os.getenv("IO_NET_API_KEY")
    base_url = os.getenv("IO_NET_BASE_URL")
    model_name = os.getenv("LLM_MODEL_NAME")

    if not api_key or not base_url or not model_name:
        logger.error("LLM yapılandırması eksik! Lütfen .env dosyasını kontrol edin.")
        return None

    try:
        llm = ChatOpenAI(
            openai_api_key=api_key,
            openai_api_base=base_url,
            model_name=model_name,
            temperature=0, 
            max_tokens=512, 
            timeout=5 
        )
        return llm
    except Exception as e:
        logger.error(f"LLM başlatılırken hata: {e}")
        return None

def generate_answer(context, query, chat_history=""):
    print("\n" + "="*50)
    print("LLM'E GÖNDERİLEN BAĞLAM (BUNLARI OKUYOR):")
    print(context)
    print("="*50 + "\n")
    
    llm = get_llm()
    if not llm:
        return "Sistem hatası: LLM servisine bağlanılamadı."

    prompt_template = """
    You are an advanced, professional AI Knowledge Assistant.
    Your task is to answer the user's question using ONLY the provided "Context".
    Use "Chat History" to understand the conversation flow, but ground all facts strictly in the "Context".
    
    CRITICAL LANGUAGE RULE:
    You MUST detect the language of the "User Question". 
    If the "User Question" is in Turkish, you MUST answer ENTIRELY in Turkish.
    Even if the "Context" is in English, you must translate the relevant information natively into Turkish. 
    DO NOT leave English words in parentheses. DO NOT mix languages. Write like a native speaker.
    
    RULES:
    1. If the answer is NOT in the Context, DO NOT make up info. Output exactly: "Üzgünüm, yüklediğiniz belgelerde bu sorunun cevabını bulamadım."
    2. Be direct, clear, and modular in your explanation.
    
    Chat History:
    {chat_history}
    
    Context:
    {context}
    
    User Question: {query}
    
    Answer:
    """
    
    prompt = PromptTemplate(
        template=prompt_template,
        input_variables=["context", "query", "chat_history"]
    )
    
    try:
        chain = prompt | llm
        response = chain.invoke({"context": context, "query": query, "chat_history": chat_history})
        return response.content
        
    except Exception as e:
        logger.error(f"LLM API hatası: {e}")
        return "Cevap üretilirken bir API hatası oluştu."