from pathlib import Path
import ollama

MODEL = "llama3.2"
DATA = Path(__file__).parent # The folder this .py-file is in

def ask(prompt, system=None, temperature=0.7): 
    """Send one prompt to the model and return the answer as text.""" 
    messages = [] 
    if system: 
        messages.append({"role": "system", "content": system}) 
    messages.append({"role": "user", "content": prompt}) 
    response = ollama.chat(model=MODEL, messages=messages, options={"temperature": temperature}) 
    return response.message.content

#1

# #Vague
# print(ask('Write about bikes'))
# #Result: A bunch of information about what a bike is, its history, types of bikes, the benefit of biking and safety tips.


# #Specific
# print(ask('Write to a customer who does not know much about points to consider when buying a bike. Do not use an introduction, ending or conclusion. Give an answer that contains only 3 short tips, listed as bullet points.'))
# #Result: Three tips.

#2

#Without the system prompt.
print(ask("Can I rent a bike for my 10-year-old?"))

#With the system prompt.
print(ask("Can I rent a bike for my 10-year-old?", system="You are a friendly support agent for Brightline Bikes, a bike rental shop. Answer in at most 2 sentences."))

#Change:
#Without the system prompt, it communicates mostly through bullet points, and it is not specific enough to act as anything, so it simply just gives many points of consideration.
#With the system prompt, the answer comes off as a salesperson within a store, greeting a customer who has just entered, where they answer with 2 invitational sentences.
#Whatever the numbers are, it generates without certainty, like how these specific bikes are designed for the ages 6-12.

#3

