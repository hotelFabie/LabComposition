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

jobs : list[JobAd] = []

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

def extract_job(text) -> JobAd:

    #システムかユーザーの視点から？
    prompt = f"""
    Extract job information in a way that conforms to the given model schema.
    Do not make up any information.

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

        job = extract_job(text)
        jobs.append(job)