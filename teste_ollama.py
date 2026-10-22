from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="qwen2.5:7b",
    temperature=0,
    num_ctx=4096
)

resposta = llm.invoke(
    "Explique resumidamente o que são sistemas multiagentes."
)

print("\nRESPOSTA:")
print(resposta.content)

print("\nTOKENS:")
print(resposta.usage_metadata)