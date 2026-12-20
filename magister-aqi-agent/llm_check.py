from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="qwen3.5:9b",
    temperature=0,
    reasoning=False,
    num_ctx=8192,
)

response = llm.invoke(
    "Odpowiedz po polsku jednym zdaniem: czy brak pomiaru PM10 oznacza zero?"
)
print(response.content)
