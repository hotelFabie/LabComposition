import os
import ollama
from pathlib import Path
from pydantic import BaseModel, ValidationError
from typing import Literal

#-----1-----
#Not specified how this was to be read, so I just changed in the .csv file directly.

#-----2-----

MODEL = "llama3.2"

path = Path(__file__).parent 

#jobs : dict[str, JobAd] = {}

#Job ad schema
class JobAd(BaseModel):
    title : str
    company : str
    level : Literal["junior", "mid", "senior", "unknown", "other"]
    remote : Literal["remote", "hybrid", "on-site", "unknown"]
    must_have : list[str]
    nice_to_have : list[str]
    salary : str | None
    deadline : str | None

base_prompt =  f"""
Extract job information in a way that conforms to the given model schema.
Do not make up any information.
"""

#v1 - rule for unknown values
v1_prompt = base_prompt + f"""

Rules for unknown values:
- Mark with 'unknown' if the job level is not explicitly specified.
- Mark with 'unknown' if the remote description is not mentioned.
"""

#v2 - rule for must haves
v2_prompt = v1_prompt + f"""

Rule for must_have:
- These skills must have been mentioned as required by the advertisement.
- If a skill is mentioned as a plus, it it is not a must_have. 
"""

#v3 - few shot examples
v3_prompt = v2_prompt + f"""

Example 1:

Job advertisement:
"We are looking for a Junior Python Developer.
Python and SQL are required. Experience with Azure
is only a positive. The position is fully remote."

Expected extraction:
- level: junior
- remote: remote
- must_have: ["Python", "SQL"]
- nice_to_have: ["Azure"]

Example 2:

Job advertisement:
"We are looking for a Senior Backend Developer, 
with required 6+ years experience of TypeScript, Node.js and React.
We expect you to know how to work with Redis, and it is a plus if you have worked with GraphQL.
You work only on-sight.

Expected extraction:
- level: expert
- remote: on-site
- must_have: ["TypeScript", "Node.js", "React"]
- nice_to_have : ["GraphQL"]
"""

prompts = {
    "v0_baseline" : base_prompt,
    "v1_unknown" : v1_prompt,
    "v2_must_have" : v2_prompt,
    "v3_few_shot" : v3_prompt
}

import pandas as pd

labels = pd.read_csv("job_labels.csv")
print(labels.head()) #Overview


def extract_job(text, prompt) -> JobAd:

    #システムかユーザーの視点から？
    full_prompt = f"""
    {prompt}

    Job ad data:
    ###
    {text}
    ###
    """

    response = ollama.chat(model=MODEL, format=JobAd.model_json_schema(), messages=[{"role" : "user", "content" : full_prompt}], options={"temperature": 0})

    #Trying twice before shutdown.
    for i in range(2):
        try:
            job_ad = JobAd.model_validate_json(response.message.content)
            print("JobAd created.")
            return job_ad

        except ValidationError:
            if i == 1:
                raise ValidationError

#試してみる:
#https://stackoverflow.com/questions/10377998/how-can-i-iterate-over-files-in-a-given-directory




#----- ----- -----

#https://stackoverflow.com/questions/1388818/how-can-i-compare-two-lists-in-python-and-return-matches
def evaluate(job, label) -> float:
    score = 0

    if job.level.lower() == label['level'].lower():
        score += 1

    if job.remote.lower() == label['remote'].lower():
            score += 1

    actual_skills = {skill.strip().lower() for skill in label["must_have"].split(";")}

    found_skills = {skill.strip().lower() for skill in job.must_have}

    score += (len(actual_skills & found_skills) / len(actual_skills))

    return score


#https://stackoverflow.com/questions/1388818/how-can-i-compare-two-lists-in-python-and-return-matches
def evaluate(job, label) -> float:
    score = 0

    if job.level.lower() == label['level'].lower():
        score += 1

    if job.remote.lower() == label['remote'].lower():
            score += 1

    actual_skills = {skill.strip().lower() for skill in label["must_have"].split(";")}

    found_skills = {skill.strip().lower() for skill in job.must_have}

    score += (len(actual_skills & found_skills) / len(actual_skills))

    return score

def evaluate_all(jobs, labels) -> float:
    total_score = 0

    for file, job in jobs.items():
        label = labels.loc[labels['file'] == file].iloc[0] #Just going to be 1 regardless.

        score = evaluate(job, label)

        print(f"file: {file}: {round(score,1)} / 3.0")

        total_score += score

    print(f"total: {round(total_score,1)} / 30.0")

    return total_score

#Iterate through every part in the job_ads folder.

for ver, prompt in prompts.items():
    print(f"currently: {ver}")

    jobs : dict[str, JobAd] = {}
    
    for filename in os.listdir("job_ads"):
        if filename.endswith(".txt"):
            with open(f'job_ads/{filename}') as file:
                text = file.read()

            job = extract_job(text, prompt)
            jobs[filename] = job

    total_score = evaluate_all(jobs, labels)
    print(f'total score: {total_score}')
#-----3-----


#----- ----- -----

#MOVING UP ALL PROMPTS TO MAKE THIS MORE SWIFT IN EXECUTION.