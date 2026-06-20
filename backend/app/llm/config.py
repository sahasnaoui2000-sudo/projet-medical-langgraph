import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class LLMConfig:
    """Configuration class for LLM Provider settings."""
    
    PROVIDER = os.getenv("MODEL_PROVIDER", "mock").lower()
    MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    @classmethod
    def is_configured(cls) -> bool:
        if cls.PROVIDER == "openai" and not cls.OPENAI_API_KEY:
            return False
        return True
