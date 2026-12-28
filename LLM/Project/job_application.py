import ollama
from pydantic import BaseModel, ValidationError
from typing import Literal

MODEL = "llama3.2"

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

def extract_job(text):
    response = ollama.chat(model=MODEL, messages=messages, options={"temperature": 0})
    #return response.message.content

    #Using Ollama for this to work.
    #format=JobAd-model_json_schema(), temperature=0

    #"Catch ValidationError and try once more"

    try:
        pass

    except ValidationError:
        pass