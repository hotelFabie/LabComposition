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

#-----

#7

# print(ask("Can you give an explanation of how e-bike batteries work? Don't use technical words."))

# print(ask("Use words a 12-year-old understands, and compare the battery to something from everyday life."))
# #This second answer gives more certainty and positivity, and it actually uses fewer technical words than the prompt where we explicitly request for them to not be
# #included.

#-----

#8
#Iterate. Write a prompt for a product text about the cargo bike: exactly 3 sentences.
#Improving the prompt at least three times. 

#Keeping every version in a comment, write what was changed.

cargo_prompt_base = f"""

Rental data: 
###
{rental_prices_data}
###
"""

#v1:
# print(ask("Give me information about the cargo bike." + cargo_prompt_base))
#Result: It gives info about the cargo bike, but also a lot of general information not specific to a cargo bike.

#VERSION 1, TEXT:
# Here's the product information about the cargo bike:

# **Product Details:**

# * Name: Cargo Bike
# * Price per day: €45
# * Discount for rentals of 3 days or more: 15% off total price
# * Equivalent to 5 days: €45 x 5 = €225 (same as 7 days)
# * Weekly equivalent: 7 days = €45 x 7 = €315 (same as 5 days)
# * Discounts for longer rentals apply automatically
# * Deposit required: €100 (for e-bikes and cargo bikes)
# * Deposit paid back when bike is returned without damage
# * Minimum age requirement for e-bikes and cargo bikes: 16 years old
# * Child seat: €5 per rental (not per day)
# * Phone holder: €2 per rental (not per day)

# **Additional Information:**

# * Helmets are provided free of charge with every rental
# * Rentals of 3 days or more qualify for a 15% discount
# * A week's rental (7 days) is equivalent to 5 days in terms of price
# It seems like you forgot to ask a question or provide a topic for me to help with. Would you like to ask a question, share a problem, or discuss a topic? I'm here to help!

# #v2:
# print(ask("Give me information about the cargo bike. The answer must be exactly 3 sentences." + cargo_prompt_base))
# #Result: 3 sentences. Already explains about the price.

#VERSION 2, TEXT:
# Here is the product information about the cargo bike in exactly 3 sentences:
# The cargo bike rental costs 45 euro per day, with discounts available for rentals of 3 days or more. Rentals of 3 days or more receive a 15% discount, 
# and a week-long rental costs the same as a 5-day rental. To rent a cargo bike, customers must be at least 16 years old and are required to pay a 100 euro deposit, 
# which is returned when the bike is returned without damage.


#v3:
# print(ask("Give me information about the cargo bike. Make sure to mention the price. The answer must be exactly 3 sentences." + cargo_prompt_base))
# #Result: More descriptive, but does not give us information about the space for children.

#VERSION 3, TEXT:
# A cargo bike is a versatile, eco-friendly transportation option that allows riders to carry passengers or goods, 
# making it an ideal choice for families, commuters, or businesses. 
# The rental price for a cargo bike is 45 euro per day, with discounts available for longer rentals and members. 
# Additionally, customers must be at least 16 years old to rent a cargo bike, 
# and a deposit of 100 euro is required for e-bikes and cargo bikes, which is refundable upon return.

#v4
print(ask("Give me information about the cargo bike. Make sure to mention the price, and exactly how many children it can fit. The answer must be exactly 3 sentences." + cargo_prompt_base))
#Result: Seemingly entirely correct.

#VERSION 4, TEXT:
# A cargo bike is a type of bike designed to carry children or cargo, and it can fit 2 children. 
# The rental price for a cargo bike is 45 euro per day, with discounts available for longer rentals. 
# Additionally, a 100 euro deposit is required for cargo bike rentals, 
# but it will be returned when the bike is returned without damage.

#---

#9

#Basis to rewrite it.
#Role: Who should the model be?
#Task: What exactly should it do?
#Context: What does it need to know?
#Format: What should the answer look like?
#Examples: Can you show what you want?
#Constraints: What are the rules?

#Before
#"Help me with an email to a customer."

#After
#Role: You are an expert on customer service.
#Task: Answer the provided questions from the customer.
#Context: The contents of the message
#Format: At most 4 sentences, kind introduction, kind greeting in the end. 
#Examples: *If possible, two earlier mails concerning the same issue, otherwise none*
#Constraints: Only use the customer's message to answer.  

#---

#Jag kan skriva in saker här, det är nemas proppi. =]

#10

#Write a system prompt that makes the model ask a follow-up question when important information is missing, instead of guessing.
#Test it with the following: 
#-"I want to rent a bike."
#-"I want to rent a city bike for 2 days from Monday."

# prompt_context = f"""
# Rental data:
# ###
# {rental_prices_data}
# ###
# """

system_prompt = "You are a customer service representative for a bike store. Before confirming the request, check if minimum information (bike type, rental duration, start date) is provided. If important information is missing or unclear, ask 1 concise follow-up question. Do not guess or assume missing information. If all minimum information is available, summarise and confirm the user's request."

#Rent a bike.
print(f'PROMPT 1\n{ask("I want to rent a bike.", system=system_prompt)}')
#Will ask for a specific type of bike, to start with.

#Rent a city bike for 2 days from Monday.
print(f'PROMPT 2\n{ask("I want to rent a city bike for 2 days from Monday.", system=system_prompt)}')
#Result: Just a confirmation, as in: "To confirm, you'd like to ... for ..., correct?"