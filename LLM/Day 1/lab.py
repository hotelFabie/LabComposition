import ollama
MODEL = "llama3.2"

# #:::1
# #一 
# #>>> What is the capital of Stockholm?
# #Stockholm is a city, not a country. It is the capital and largest city of Sweden. So, there is no capital of Stockholm, as it is already the capital of Sweden.

# #二
# # >>> How do you say "Hello" in Russian?
# # In Russian, there are a few ways to say "Hello":

# # - "Zdravstvuyte" (ZDRAHV-stvoo-yeh-teh) - This is a formal way of saying "Hello" and literally means "You're welcome".
# # - "Privyet" (PREE-vyet) - This is an informal way of saying "Hello" and is often used among friends or in casual situations.
# # - "Svoi dni" (SVOY dnee) - This means "good day" or "have a good day".

# # Note that in Russian culture, it's customary to greet someone with a handshake or a kiss on the cheek, depending on the level of formality and the relationship with the person.

# #三
# # >>> What does 'lagom' mean in English?
# # "Lagom" is a Swedish word that means "not too little, not too much, just right." It's often used to describe a balanced or moderate approach to something, whether it's eating, spending, or just life in 
# # general.

# # In Sweden, "lagom" is considered a key concept that values simplicity, sustainability, and contentment. It's often associated with the traditional Swedish values of frugality, self-sufficiency, and a 
# # strong connection to nature.

# # In modern times, "lagom" has gained popularity worldwide as a way of life, encouraging people to focus on what's truly important and to find contentment in the simple things.

# #:::2
# response = ollama.chat(model=MODEL, messages=[{"role" : "user", "content": "Explain what a large language model is in two sentences."}])
# text = response.message.content
# print(text)

# #Answer:
# #A large language model is a type of artificial intelligence designed to process and generate human-like language, using complex algorithms and vast amounts of training data to learn patterns and relationships in language. By learning from vast amounts of text data, large language models can generate responses to a wide range of questions, complete tasks, and even create original content, such as text or dialogue.

# #:::3
# print(f'Prompt tokens: {response.prompt_eval_count} | Answer tokens: {response.eval_count}')
# #Prompt tokens: 37 | Answer tokens: 74

# text_length = len(text.split())
# print(text_length)
# #75

# print(f'Tokens per word: {round(response.eval_count / text_length, 2)}')
# #Between about 1.15-1.2

# #:::4
# response = ollama.chat(model=MODEL, messages=[{"role" : "user", "content": "Explain what a large language model is in two sentences."}])
# text = response.message.content
# print(text)

def ask(prompt, temperature=0.7) -> None:
    response = ollama.chat(model=MODEL, messages=[{"role" : "user", "content" : prompt}], options={"temperature" : temperature})

    print(response.message.content)

# ask("Write 'Good day' in 3 different languages.")

# # 1. French: "Bonne journée" (pronounced "bone zhoh-reh")
# # 2. Spanish: "Buenos días" (pronounced "bweh-nohs dee-ahs")
# # 3. German: "Guten Tag" (pronounced "goo-ten tahg")

# #:::5
# prompt = "Suggest one name for a new bike shop. Answer with the name only."

# #Temperature: 0
# for i in range(3):
#     ask(prompt, temperature=0)
# #Same result every time: Pedal & Co.

# #Temperature: 1.5
# for i in range(3):
#     ask(prompt, temperature=1.5)
# #Three of several somewhat similar and possible results: Wheels & Co., Pedal & Co., Gearheads Garage

# #A higher temperature tends to give more creative and less straight-to-the-point names, such as merging together a word related to bikes alongside a suffix/prefix attached to it.

# #:::6
# ask('My name is Alex.')
# ask('What is my name?')
# #The model has no memory implemented, so each call is seen as separate and non-related.

# #:::7
# ask('What is the newest version of Python you know about?')
# #It suggests that you check the official Python website to find current or upcoming versions.

# ask('What happened in the news yesterday?')
# #It mentions that it cannot provide real-time news, and suggests news-related resources. 

# #We aren't actively inserting or training the model, so its knowledge base is only the data it was trained on. 
# #It has for example been trained - not equally thoroughly - on different languages which do not have full support, so it is as good in the languages
# #as how it has been trained: https://ollama.com/library/llama3.2

# #:::8
# for i in range(5):
#     ask('How many times does the letter r appear in the word strawberry?')
# #Answers: 'three', 'twice', 'twice', 'twice', '3'

# print('strawberry'.count('r'))
# #Answer: 3

#A token mustn't be a full word, it can be a big or a small part of a word. So first of all, it doesn't count every letter with a function.
#Secondly, since models are prediction based, it can likely have each token with every unique r correctly and still not consider counting. 
#So the model either isn't very sophisticated, or it doesn't have a separate more logical part attached in the generation pipeline.

#:::9
#A chatbot never actually knows what you say, but works as a guessing machine. It reads your message and creates small units called tokens, and uses those and the
#information it has been trained on to guess the next token, like the token 'co' having a big chance of shaping the word "coexist" with the likely token "exist", or the second most common being "working".
#So when the chatbot has underwent training, it has learned how to break down words into patterns, where common words which are crucial to be known for a comprehensible output are often one token.
#By default, a chatbot will predict what to say based on the most likely next token, but you can also increase its temperature, 
#in otherwords the increased chance of it picking less likely words, to make it seem more colorful in its conversation style.
#In short, the chatbot is not as smart as you might think, since it does not consider information contextually.

#:::10
import time

MODEL_VER_1B = "llama3.2:1b"

#Just being consistent with the formatting, so another method will be necessary.
def ask_1b(prompt, temperature=0.7) -> None:
    response = ollama.chat(model=MODEL_VER_1B, messages=[{"role" : "user", "content" : prompt}], options={"temperature" : temperature})

    print(response.message.content)

#Llama 3.2 answers
start = time.perf_counter()

ask("What is the northernmost city of Hokkaido called?")

ask("What is the distance between Stockholm and Nairobi?")

ask("What are some cities I should visit?")

print(f'Iteration through all the questions with Ollama 3.2: {time.perf_counter() - start}')

#Llama 3.2-1b counterpart answers
start_1b = time.perf_counter()

ask_1b("What is the northernmost city of Hokkaido called?")

ask_1b("What is the distance between Stockholm and Nairobi?")

ask_1b("What are some cities I should visit?")

print(f'Iteration through all the questions with Ollama 3.2-1b: {time.perf_counter() - start_1b}')

#It takes about twice the amount of time to iterate through all questions with 3.2, in comparison to its light version 3.2-1b.

#The answers differ a bit every time, but the light model definitely gives fewer examples and shorter, more general answers.
#On facts, it guesses closer to the area we're more curious about with the normal 3.2 model, where it always picks a place in Japan on the first question, and never Japan with 3.2-1b.