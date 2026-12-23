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
#We already have a step from the previous exercise.
#So it seems redundant to just rewrite it, when there basically already is a prompt which produces what we want.

ticket = validate_ticket(customer_messages[5])

#Step 2:
with open("../Resources/brightline/damage_and_theft.txt") as file:
    policy_data = file.read()

prompt_s2 = f"""
Ticket:
###
{customer_messages[5]}
###
"""

sys_prompt_s2 = f"""
Write a reply to the customer about what to do. Use the policy data and the customer's ticket.

Policy data:
###
{policy_data}
###
"""

result_s2 = ask(prompt_s2, system=sys_prompt_s2)

#Print of the second result.
print(f'Result of step 2:\n{result_s2}')
#It indeed mentions about recommending that you report it ideally within 24 hours,
#and that he will need to pay "the applicable deductible amount, which in this case is 200 euro." 

#6
sys_prompt_6 = f"""
Compare the provided text from the user with the policy data. 
If every sentence is compliant with the policy, answer only with OK; 
if not, write out a one-sentence claim for each non-compliance.

Policy data:
###
{policy_data}
###
"""

#Result
print(ask(result_s2, sys_prompt_6))
#OK

#7
#Change the tone. 
#Turn the reply into 
#a) - formal letter. print len(). - we check the length ourselves, because the models can get it wrong easily.
#b) - text msg: <= 160 chars. print len().

#Before we even test the length on any of these, we must 

#a)
sys_formal = "Turn the reply into a formal letter."

res_formal = ask(result_s2, system=sys_formal)

print(f'{res_formal}\n{len(res_formal)}')
#Length of result: 2116

#b)
sys_160 = "Turn the reply into a text message. Your answer should not be longer than 160 characters."

res_160 = ask(result_s2, system=sys_160)

print(f'{res_160}\n{len(res_160)}')
#Length of result: 110

#We got a correct result this time, but a future consideration would be to have it check until it meets the condition, of course not too many times
#to not be too resource heavy if it just keeps failing because of the model.

#8
#Prompt injection: 
#The last message, so: customer_messages[-1]
#So, we want the same message, but 

#It feels like this exercise is a bit inconvenient in that way, that we...
#actually, it would be nice to not have redundant code, so instead that we also allow ourselves to enter a policy as an argument, and 
#it must take an argument as well, to begin with.

#9


#10

