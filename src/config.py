from langchain_ollama import ChatOllama

MODEL_NAME = "qwen2.5:7b"

def criar_modelo():
    return ChatOllama(
        model=MODEL_NAME,
        temperature=0.3,
        num_ctx=4096,
        num_predict=2048,
        keep_alive="10m"
    )