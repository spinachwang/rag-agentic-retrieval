import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = os.getenv("DATABASE_PATH", str(BASE_DIR / "data" / "rag_database.db"))

# API Keys
MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "")
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")

# API Endpoints
MINIMAX_CHAT_URL = os.getenv("MINIMAX_CHAT_URL", "https://api.minimax.chat/v1/text/chatcompletion_v2")
DASHSCOPE_EMBED_URL = os.getenv("DASHSCOPE_EMBED_URL", "https://api.minimax.chat/v1/embeddings")

# Models
CHAT_MODEL = os.getenv("CHAT_MODEL", "MiniMax-M2.7")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "embo01")
EMBEDDING_DIMENSIONS = int(os.getenv("EMBEDDING_DIMENSIONS", "1536"))

# Settings
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "2000"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "10"))

# Ensure directories exist
(BASE_DIR / "data").mkdir(exist_ok=True)
(BASE_DIR / "logs").mkdir(exist_ok=True)