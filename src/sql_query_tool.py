from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain_ollama import ChatOllama
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "chat_history.db"

def create_sql_agent_for_db(model_name: str = "llama3.2"):
    """Aşure'nin SQL uzmanı modu"""
    db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")

    
    llm = ChatOllama(
        model=model_name, 
        temperature=0,
        system="Senin adın Aşure'sin. Sen bir SQL uzmanısın. Veritabanı hakkında sorulan sorulara Türkçe cevap ver. Tabloları ve verileri analiz et."
    )

    agent = create_sql_agent(
        llm=llm,
        db=db,
        agent_type="openai-tools",
        verbose=True,
        handle_parsing_errors=True
    )
    return agent

def is_sql_query(message: str, intent_label: str = "") -> bool:
    """
    Sadece classifier 'sql' dediyse veya net SQL kelimeleri varsa.
    Artık 'kaç' gibi genel kelimelerde patlamayacak.
    """
   
    if intent_label == "sql":
        return True

    
    msg_lower = message.lower()
    strong_sql_keywords = [
        "tabloda", "veritabanında", "sql", "sorgula", 
        "csv'de", "kayıtlarda", "verilerde ara"
    ]
    
    return any(kw in msg_lower for kw in strong_sql_keywords)