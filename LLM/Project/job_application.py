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

jobs : dict[str, JobAd] = {}

#Job ad schema
class JobAd(BaseModel):
    title : str
    company : str
    level : Literal["junior", "mid", "senior", "unknown", "other"]
    remote : Literal["remote", "hybrid", "senior", "on-site", "unknown"]
    must_have : list[str]
    nice_to_have : list[str]
    salary : str | None
    deadline : str | None

base_prompt =  f"""
Extract job information in a way that conforms to the given model schema.
Do not make up any information.
"""

def extract_job(text, prompt) -> JobAd:

    #システムかユーザーの視点から？
    full_prompt = f"""
    {prompt}

    Job ad data:
    ###
    {text}
    ###
    """

    response = ollama.chat(model=MODEL, format=JobAd.model_json_schema(), messages=[{"role" : "user", "content" : prompt}], options={"temperature": 0})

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

#Iterate through every part in the job_ads folder.

for filename in os.listdir("job_ads"):
    if filename.endswith(".txt"):
        with open(f'job_ads/{filename}') as file:
            text = file.read()

        job = extract_job(text, base_prompt)
        jobs[filename] = job

#-----3-----

import pandas as pd

labels = pd.read_csv("job_labels.csv")
print(labels.head()) #Overview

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


def evaluate_all(jobs, labels) -> float:
    total_score = 0

    for file, job in jobs.items():
        label = labels.loc[labels['file'] == file].iloc[0] #Just going to be 1 regardless.

        score = evaluate(job, label)

        print(f"file: {file}: {round(score,1)} / 3.0")

        total_score += score

    print(f"total: {round(total_score,1)} / 30.0")

    return total_score

evaluate_all(jobs, labels)

#v1

#v2

#v3