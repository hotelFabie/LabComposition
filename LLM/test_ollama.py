import ollama

r = ollama.chat(model='llama3.2', messages=[{"role" : "user", "content": "Say hello!"}])
print(r.message.content)
#Answer: Hello! It's nice to meet you. Is there something I can help you with or would you like to chat?