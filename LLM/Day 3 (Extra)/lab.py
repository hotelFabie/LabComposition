import json
import ollama
from pathlib import Path
from pydantic import BaseModel, Field
from typing import Literal

import pydantic

MODEL = "llama3.2"
#DATA = Path(__file__).parent #ここから見ましょうから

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

#-----

#1 
"""
def summarise(text : str) -> None:
    print(ask(text, system="Summarize the customer's message into one concrete sentence."))
"""

with open(f'../Resources/brightline/customer_messages.txt') as file:
    customer_messages_raw = file.read()

customer_messages : list[str] = customer_messages_raw.split("---")

"""
for message in customer_messages:
    summarise(message)
"""

#-----

#2

"""
def jsonify(text : str):
    return ollama.chat(model=MODEL, format="json", messages=[
        {"role" : "system", "content" : "Extract the customer's name, the bike type and the problem."}, 
        {"role" : "user", "content" : text}
    ])

#Store the JSON data.
data = json.loads(jsonify(customer_messages[0]).message.content)

print(data)
"""

#Result:
#{"Customer's Name": 'Laura', 'Bike Type': 'E-bike', 'Problem': 'Battery died after 10 km'}

#-----

#3
class Ticket(BaseModel):
    category : Literal["booking", "repair", "complaint", "damage", "other"]
    urgency : int # 1-5
    customer_name : str | None
    summary : str

"""
#Specify for the system role: Mentioning what range to use, and what to consider. 
for idx, message in enumerate(customer_messages, start=1):
    response = ollama.chat(model=MODEL, format=Ticket.model_json_schema(), messages=[
        {"role" : "user", "content" : message},
        {"role" : "system", "content" : "When you convert the message, make sure the urgency is between the range of 1-5."}]
    )
    ticket = Ticket.model_validate_json(response.message.content) 
    print(f"{idx}> : {ticket}")
#Laura's entry has urgency 5, and is the only one with that level. Most messages get the urgency level 2.
"""

#4
#Basically, we rewrite what we did, but just apply the try/except cases.
#Also rewritten as a function, because there seems to an expectation that this is to return something.

def validate_ticket(message : str) -> Ticket | None:
    for _ in range(2):
        response = ollama.chat(model=MODEL, format=Ticket.model_json_schema(), messages=[
            {"role" : "user", "content" : message},
            {"role" : "system", "content" : "When you convert the message, make sure the urgency is between the range of 1-5."}]
        )
        try:
            return Ticket.model_validate_json(response.message.content) 
        except pydantic.ValidationError:
            continue
    return None

#Test:
print(validate_ticket(customer_messages[0]))
#Result: category='booking' urgency=5 customer_name='Laura' summary='E-bike battery died after 10 km, stuck at the beach'

#5

#Step 1: 
#[Pre-context]
ticket = None

#We can most likely make a ticket based on the BaseModel that we had created before.
#We have our function validate_ticket(), which will return a Ticket. The second step is not a validation point, so we must use try this.
#The thing is that, the prompt is supposed to make the Ticket.

#Do you chain prompts within each other? As in, you write it out just like that? Probably not.
#The second step is definitely easier to write, because then we have the main thing we want to send, and so we basically reverse write this.

#Step 2:
with open("../Resources/brightline/damage_and_theft.txt") as file:
    policy_data = file.read()

second_prompt = f"""
Whatever we want to happen. This is from our perspective, so write it like a request.

Policy data, and the ticket:
###
{policy_data, ticket}
###
"""

second_system_prompt = "Write a reply to the customer about what to do. Use the policy data and the customer's ticket to give an answer."

second_response = ask(second_prompt, system=second_system_prompt)

#Print of the second result.
print(f'Result of step 2:\n{second_response.message.content}')

#-----

#Thing for inspiration
    # if system:
    #     messages.append({"role": "system", "content": system})
    # messages.append({"role": "user", "content": prompt})

    # response = ollama.chat(model=MODEL, messages=messages, options={"temperature": temperature})
    # return response.message.content

#6


#7


#8


#9


#10

