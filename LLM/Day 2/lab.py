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

#-----

#2

# #Without the system prompt.
# print(ask("Can I rent a bike for my 10-year-old?"))

# #With the system prompt.
# print(ask("Can I rent a bike for my 10-year-old?", system="You are a friendly support agent for Brightline Bikes, a bike rental shop. Answer in at most 2 sentences."))

#Change:
#Without the system prompt, it communicates mostly through bullet points, and it is not specific enough to act as anything, so it simply just gives many points of consideration.
#With the system prompt, the answer comes off as a salesperson within a store, greeting a customer who has just entered, where they answer with 2 invitational sentences.
#Whatever the numbers are, it generates without certainty, like how these specific bikes are designed for the ages 6-12.

#-----

#3

rental_prices_path = f'{DATA}/brightline/rental_prices.txt' 

with open(rental_prices_path, 'r') as file:
    rental_prices_data = file.read()

# prompt = f"""
# How much does an e-bike cost for 3 days?

# Rental data:
# ###
# {rental_prices_data}
# ###
# """

# print(ask(prompt)) #It calculates it to 89.25 euros + deposit of 100 euros, so 189.25 euros in total.

# print(f'\nActual data:\n{(rental_prices_data)}')
# #Following the actual data, 3 days or more give 15% off, so 85% of the actual price. It is 35 euros per day, so 35 * 3 = 105 euros.
# #So:
# base_cost = (35 * 3) * 0.85
# print(base_cost) # 89.25
# #Then there is indeed the deposit of 100 euros, so it becomes the same price as it was calculated.
# #That is, if we do not buy a child seay or a phone holder. 

#-----

#4

# def get_rental_prompt(question):
#     return f"""
#     {question}

#     Rental data:
#     ###
#     {rental_prices_data}
#     ###
#     """

# #a)
# prompt_a = get_rental_prompt('Can you give a bullet list of the four bike types?')

# print(f'A:\n{ask(prompt_a)}')
# #Result: A bullet point list with each bike type.

# prompt_b = get_rental_prompt('Can you write out a Markdown table with each bike type and their price per day? Do not include additional costs.')

# #b)
# print(f'B:\n{ask(prompt_b)}')
# #Result: A Markdown format of the bike types with their prices (will look a bit uneven in the terminal, but you see what it represents).

# prompt_c = get_rental_prompt('Write out the cheapest bike type, in one word.')

# #c)
# print(f'C:\n{ask(prompt_c)}')
# #Result: Kids

#-----

#5

# customer_messages_path = f'{DATA}/brightline/customer_messages.txt' 

# with open(customer_messages_path, 'r') as file:
#     customer_messages_data = file.read()

# customer_messages_split = customer_messages_data.split("---")

# #print(customer_messages_split) <-- To preview the data.

# #Zero-shot
# zero_shot_prompt = f"""
# Classify each message as booking, repair, complaint, damager or other.

# Customer messages data:
# ###
# {customer_messages_split}
# ###
# """

# print(ask(zero_shot_prompt))
# #There are 8, in this order: booking, booking, complaint, repair, booking, complaint, booking, other

# #Few-shot
# few_shot_prompt = f"""
# Classify each message as booking, repair, complaint, damager or other.

# Message: The bike battery ran out, and I can not proceed forwards to my destination in this pace. Can you please help me?
# Category: repair

# Message: I want to book an e-bike for me and my friend, since we want to go out and travel! 
# Category: booking

# Message: The bike I received was completely different from the picture, and it doesn't even work! I've payed for nothing!
# Category: complaint

# Customer messages data:
# ###
# {customer_messages_split}
# ###
# """

# print(ask(few_shot_prompt))

#Technically 11 due to pre-training, but there are actually 8.
#In the following order: complaint, booking, complaint, repair, other, complaint, booking, other.

#They are the same on everything except:
#1: booking vs. complaint
#5: booking vs. other

#-----

#6

# membership_path = f'{DATA}/brightline/membership.txt' 

# with open(membership_path, 'r') as file:
#     membership_data = file.read()

# prompt_start = "A member rents 2 e-bikes for 4 days. What is the total price?"

# prompt_step_description = "Calculate it step by step, and then give the total."

# prompt_base = f"""

# Rental data and membership data:
# ###
# {rental_prices_data, membership_data}
# ###
# """

# membership_path = f'{DATA}/brightline/membership.txt' 

# with open(membership_path, 'r') as file:
#     membership_data = file.read()

# #Without steps
# print(f'--WITHOUT STEPS--\n{ask(prompt_start + prompt_base)}')

# #With steps
# print(f'--WITH STEPS--\n{ask(prompt_start + prompt_step_description + prompt_base)}')

# actual_total = ((35 * 4 * 2) * 0.85) * 0.9
# print(actual_total) #214.2

# #In one fortunate case, it calculated both to be the actual total 214.2, and sometimes values within a range between half and double the real total. 

#7
#Say what to do, not only what not to do.
#Ask for an explanation of how e-bike batteries work.
#First, #Don't use technical words.
#Then, with "Use words a 12-year-old understands, and compare the battery to something from everyday life."

print(ask("Can you give an explanation of how e-bike batteries work? Don't use technical words."))

print(ask("Use words a 12-year-old understands, and compare the battery to something from everyday life."))
#This second answer gives more certainty and positivity, and it actually uses fewer technical words than the prompt where we explicitly request for them to not be
#included.

#8
