from pathlib import Path
import ollama

MODEL = "llama3.2"
DATA = Path(__file__).parent #ここから見ましょうから

#どこでも使っている
def ask(prompt, system=None, temperature=0.7):
    """Send one prompt to the model and return the answer as text."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    response = ollama.chat(model=MODEL, messages=messages, options={"temperature": temperature})
    return response.message.content

#Want to emphasize the type hints this time. 

#1 
def summarise(text : str) -> None:
    print(ask(text, system="Summarize the customer's message into one concrete sentence."))

with open(f'../Resources/brightline/customer_messages.txt') as file:
    customer_messages_raw = file.read()

customer_messages : list[str] = customer_messages_raw.split("---")

for message in customer_messages:
    summarise(message)

#2

#3


#4


#5


#6


#7


#8


#9


#10

