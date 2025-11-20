import os
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_openai_client() -> OpenAI:
    """Initialize and return OpenAI client with API key from environment"""
    api_key = os.getenv("OPENAI_KEY")
    if not api_key:
        raise ValueError("OPENAI_KEY not found in environment variables")

    return OpenAI(api_key=api_key)

# Global client instance for reuse
_client = None

def get_client() -> OpenAI:
    """Get cached OpenAI client instance"""
    global _client
    if _client is None:
        _client = get_openai_client()
    return _client