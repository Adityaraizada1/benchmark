"""
Ollama Offline Client Adapter.

Enables offline LLM capabilities (Llama 3, Mistral, Qwen, Phi, etc.) via
a local Ollama server. Falls back gracefully if Ollama is offline.
"""

from config.settings import OLLAMA_HOST, OLLAMA_MODEL
from config.logging_config import setup_logging
import requests

logger = setup_logging("ai.local_llm")


def is_ollama_available() -> bool:
    """Check if the local Ollama server is running and accessible."""
    try:
        resp = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=2)
        return resp.status_code == 200
    except Exception:
        return False


def generate_local_llm_response(prompt: str, system_prompt: str = "") -> str:
    """
    Generate response from a local Ollama model.
    Falls back to None if Ollama is not running or the model is not found.
    """
    if not is_ollama_available():
        logger.warning(f"Ollama server not running at {OLLAMA_HOST}. Offline AI features will use rule-based fallback.")
        return None

    try:
        import ollama
        client = ollama.Client(host=OLLAMA_HOST)
        
        # Check if the requested model is pulled, otherwise pull it or return None
        models_list = client.list()
        pulled_models = [m.get("model") for m in models_list.get("models", [])]
        
        # Exact match or prefix match (e.g. llama3.2 vs llama3.2:latest)
        model_exists = False
        for m in pulled_models:
            if OLLAMA_MODEL in m or m in OLLAMA_MODEL:
                model_exists = True
                break
                
        if not model_exists:
            logger.warning(f"Model '{OLLAMA_MODEL}' is not pulled in Ollama. Pull it using `ollama pull {OLLAMA_MODEL}`.")
            return None

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        logger.info(f"Generating insight summary offline using local model: {OLLAMA_MODEL}")
        response = client.chat(model=OLLAMA_MODEL, messages=messages)
        return response["message"]["content"]

    except Exception as e:
        logger.error(f"Local Ollama generation failed: {e}")
        return None
