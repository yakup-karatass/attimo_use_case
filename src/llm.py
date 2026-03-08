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
        logger.error("LLM configuration is missing! Please check the .env file.")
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
        logger.error(f"LLM initialization error: {e}")
        return None

def generate_answer(context, query, chat_history=""):
    llm = get_llm()
    if not llm:
        return "System error: Could not connect to LLM service."

    prompt_template = """
    You are a knowledge assistant. Answer the user's question based ONLY on the provided context below.
    Use the chat history for conversational flow but only state facts from the context.
    
    Language: detect the language of the user question and reply in the same language.
    If the question is in Turkish, respond fully in Turkish (translate context if needed, no mixed languages).
    
    If the answer is not in the context, say: "I'm sorry, I couldn't find the answer to this question in the documents you uploaded."
    Keep your answers clear and to the point.
    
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
        logger.error(f"LLM API error: {e}")
        return "An API error occurred while generating the answer."