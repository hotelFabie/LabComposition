import os
import ollama
from pathlib import Path
from pydantic import BaseModel, ValidationError
from typing import Literal

##############
#   PART 1   #
##############


#-----1-----
#Not specified how this was to be read, so I just changed in the .csv file directly.

#-----2-----

MODEL = "llama3.2"

path = Path(__file__).parent 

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

#-----3-----

base_prompt =  f"""
Extract job information conforming to given model schema.
Do not make up any information.
"""

#v1 - rule for unknown values
v1_prompt = base_prompt + f"""

Rules for unknown values:
- Use 'unknown' only if job level is not specified.
- Use 'unknown' only if work location is not specified.
"""
# - Never guess based on company or job title.
# remote arrangement

#v2 - rule for skills (only considering must_have limits its scope of consideration.)
v2_prompt = v1_prompt + f"""

Rules for skills:
- must_have: Skills required by employer.
- nice_to_have: Skills that are plus, preferred, beneficial, advantageous. 
"""
#- General responsibilities are not skills.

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
#print(labels.head()) #Overview, if necessary.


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

#Alternatives, depending on what I want to test:
#for ver, prompt in list(prompts.items():
#list(prompts.items())[-1]

#Iterate through every part in the job_ads folder.
#https://stackoverflow.com/questions/10377998/how-can-i-iterate-over-files-in-a-given-directory

# for ver, prompt in prompts.items():
#     print(f"currently: {ver}")

#     jobs : dict[str, JobAd] = {}

#     for filename in os.listdir("job_ads"):
#         if filename.endswith(".txt"):
#             with open(f'job_ads/{filename}') as file:
#                 text = file.read()

#             job = extract_job(text, prompt)
#             jobs[filename] = job

#     total_score = evaluate_all(jobs, labels)
#     print(f'total score: {total_score}')

#Explanation:
#Providing instructions that are prone to draw conclusions that information is missing will perform negatively, because
#we aren't providing a complementary instruction about the known values.
#These limitations work better in tandem with the few-shot examples, because they work as a guideline for what is expected as a final result,
#and therefore they will less likely remove important information when they know better what the result should look like.

#-----4-----

def find_inventions(jobs, ad_texts) -> dict[str, int | str]:
    fake_salaries = []
    fake_deadlines = []
    fake_skills = []

    for file, job in jobs.items():
        ad_text = ad_texts[file].lower()

        #check for invented salary
        if job.salary is not None and job.salary.lower() not in ad_text:
            fake_salaries.append((file, job.salary))

        #check for invented deadline
        if job.deadline is not None and job.deadline.lower() not in ad_text:
            fake_deadlines.append((file, job.deadline))

        #check for invented skills
        for skill in job.must_have:
            if skill.lower() not in ad_text:
                
                fake_skills.append((file, skill))

    print("salaries:", fake_salaries)
    print("deadlines:", fake_deadlines)
    print("skills:", fake_skills)


    return {
        "salaries" : len(fake_salaries),
        "deadlines" : len(fake_deadlines),
        "skills" : len(fake_skills) 
    }

ad_texts = {}

for filename in os.listdir("job_ads"):
    if filename.endswith(".txt"):
        with open(f'job_ads/{filename}') as file:
            ad_texts[filename] = file.read()

#UNCOMMENT LATER
# print(find_inventions(jobs, ad_texts))

#Technically, it is not incorrect to insert "unknown" into the deadline and salary entries, as it presumes this to be the right thing to do when something is missing.
#It should be able to conform to the schema we have provided, so we need to make sure it makes all of these none.
#The only "issue" we really have now is that it translates "inglés" to "English", does not find it and gives us the idea that info is missing, when its just an issue
#about it translating the skill; they mean the same thing.

prompt_imp = v3_prompt + """
Salaries:
- If salary information is not specified, return null.
- Do NOT use the string "unknown" for salary.
- Format large numbers with spaces as thousands separators.

Deadlines:
- If deadline application is not specified, return null.
- Never return string "unknown" for deadline.
- Never translate or rephrase dates.

Skills:
- Keep the skill in the original language.
- Never translate a skill into another language.
"""

jobs : dict[str, JobAd] = {}

#MARKER: TESTING EVERYTHING
# for filename in os.listdir("job_ads"):
#     if filename.endswith(".txt"):
#         with open(f'job_ads/{filename}') as file:
#             text = file.read()

#         job = extract_job(text, prompt_imp)
#         jobs[filename] = job

#MARKER: TESTING ONLY ONE
# filename = os.listdir("job_ads")[0]
# with open(f'job_ads/{filename}') as file:
#     text = file.read()

# job = extract_job(text, prompt_imp)
# jobs[filename] = job

#MARKER: TESTING TRICKY ONES (TASK 10)
tricky_ads = ['07_atlas_ai_chatbot.txt', '08_orbit_python_junior_es.txt', '09_solace_tech_ninja.txt']
for ad in tricky_ads:
    with open(f'job_ads/{ad}') as file:
        text = file.read()

    job = extract_job(text, prompt_imp)
    jobs[ad] = job


print(find_inventions(jobs, ad_texts))

##############
#   PART 2   #
##############

#-----5-----
class Experience(BaseModel):
    role : str
    place : str
    years: str

class Profile(BaseModel):
    name : str
    skills : list[str]
    experience : Experience
    education : str

#-----

# base_prompt =  f"""
# Extract job information conforming to given model schema.
# Do not make up any information.
# """

# def extract_job(text, prompt) -> JobAd:

#     #システムかユーザーの視点から？
#     full_prompt = f"""
#     {prompt}

#     Job ad data:
#     ###
#     {text}
#     ###
#     """

#     response = ollama.chat(model=MODEL, format=JobAd.model_json_schema(), messages=[{"role" : "user", "content" : full_prompt}], options={"temperature": 0})

#     #Trying twice before shutdown.
#     for i in range(2):
#         try:
#             job_ad = JobAd.model_validate_json(response.message.content)
#             print("JobAd created.")
#             return job_ad

#         except ValidationError:
#             if i == 1:
#                 raise ValidationError

#Using same structure like previous extract method.
def extract_profile(text):
    prompt = f"""
    Extract job profile conforming to given model schema.
    Do not make up any information.
    
    CV text:
    ###
    {text}
    ###
    """

    response = ollama.chat(model=MODEL, format=Profile.model_json_schema(), messages=[{"role" : "user", "content" : prompt}], options={"temperature" : 0})

    for i in range(2):
        try:
            profile = Profile.model_validate_json(response.message.content)
            print("Profile created.")
            return profile

        except ValidationError:
            if i == 1:
                raise ValidationError

#Running method on available CVs.
profiles : dict[str, Profile] = {}

for filename in os.listdir("cvs"):
    if filename.endswith(".txt"):
        with open(f'cvs/{filename}') as file:
            text = file.read()

        profile = extract_profile(text)
        profiles[filename] = profile

#Proof
print(profiles)

#-----6-----

class SkillMatch(BaseModel):
    skill : str
    met : bool
    evidence : str

class SkillMatches(BaseModel):
    matches : list[SkillMatch]

#Excluded part of prompt:
#    - Never include skills that are a plus, nice to have or advantageous.

def match(job : JobAd, cv_text) -> list[SkillMatch]:
    if not job.must_have:
        return []
    
    prompt = f"""
    Evaluate how well CV matches required skills for job.

    Steps for skill evaluation:
    1. Decide whether CV provides given skill.
    2. If met is True, provide an exact quote as evidence.
    3. If met is False, evidence must be empty string.

    Matching rules:
    - Only compare with skills in the job ad. 
    - Never include skills exclusive to CV.
    - Never assume skills in CV because of education or job title.
    - Evaluate matching skill individually.   

    Required:
    ###
    {job.must_have}
    ###

    CV:
    ###
    {cv_text}
    ###

    Return a result for every must-have skill.
    """

    response = ollama.chat(
        model=MODEL,
        format=SkillMatches.model_json_schema(),
        messages=[{"role" : "system", "content" : prompt}],
        options={"temperature": 0}
    )

    #Possible that a redundancy check here would be needed as well, but it is not of highest priority 
    #unless we want to be consistent.
    result = SkillMatches.model_validate_json(response.message.content)

    matches_checked = []

    #元々、ここにはresult.matchesは使われそう。だから、それを繰り返して:
    for match in result.matches:
        if match.met and match.evidence not in cv_text:
            match.met = False
            match.evidence =  ""

        matches_checked.append(match)

    return matches_checked

#Test with sample job:
#job = jobs["01_greenleaf_junior_python.txt"]

profiles : dict[str, Profile] = {}

for filename in os.listdir("cvs"):
    if filename.endswith(".txt"):
        with open(f'cvs/{filename}') as file:
            cv_text = file.read()

        matches = match(job, cv_text)

        for item in matches:
            print(f'{filename}: {item}')

#-----7-----

def get_match_score(matches : list[SkillMatch]) -> float:
    #馬鹿馬鹿しい間違いを捕まえましょう (笑)
    if not matches: return 0

    nominator = sum(1 for item in matches if item.met)
    denominator = len(matches) * 100
    
    return nominator / denominator * 100 

def rank_jobs_to_cv(jobs, cv_text) -> list[dict]:
    rankings = []

    for filename, job in jobs.items():
        matches = match(job, cv_text)

        score = get_match_score(matches)

        rankings.append({
            "filename" : filename,
            "score" : score,
            "matches" : matches
        })

    rankings.sort(key=lambda item: item["score"], reverse=True)

    return rankings

#Manual check is quite tedious.
#What I at least do not think is that 09 should any high scoring, since it is so vague.

#Ranking presented.
for filename in os.listdir("cvs"):
    if filename.endswith(".txt"):
        with open(f'cvs/{filename}') as file:
            cv_text = file.read()

    rankings = rank_jobs_to_cv(jobs, cv_text)

    #Part for formatted output.
    print(f'[{filename}]')
    for pos, result in enumerate(rankings[0:3], start=1):
        print(f"[{pos}] {result['filename']} : {round(result['score'], 3)}]")
        for item in result['matches']:
            if item.met:
                print(f'{item.skill}: met')
            else:
                print(f'{item.skill}: not met')
    print("\n")

##############
#   PART 3   #
##############

#-----8-----

def create_cover_letter(job_ad, cv_text, match_results, feedback=""):
    
    #,,,,,
    
    sys_prompt = f"""
    ROLE:
    You are a professional cover letter writer.
    You write with a friendly and professional tone.

    
    TASK:
    Write a cover letter tailored to provided job advertisement, CV and skill match results.
    

    CONTEXT:
    - Job advertisement: What applicant applies to. 
    - CV: Information from applicant.
    - Skill match results: How well applicant matches advertisement.

    
    FORMAT:
    - Write a complete cover letter.
    - Write cover letter with same language used in job advertisement.
    Example: If job advertisement is written in Spanish, write cover letter in Spanish too.
    - Use at most 200 words.
    - Mention two or three matching skills with evidence.

    
    EXAMPLES:
    If matching skill is Python and CV says
    "Developed Python scripts to automate data processing.",
    write something like:
    "My experience developing Python scripts for automating data processing would allow me to contribute to your team.".
    

    CONSTRAINTS:
    - Use only facts from the CV.
    - Never invent experience, education or numbers.
    - Never exaggarate applicant's skills.
    - Write no longer than 200 words.
    - Never translate into another language because it is mentioned in job advertisement.

    FEEDBACK:
    If there is feedback, use it to revise the cover letter by fixing the given problems.
    
    ###
    {feedback}
    ###
    """
    #,,,,,

    user_prompt = f"""
    JOB AD: 
    ###
    {job_ad}
    ###

    CV: 
    ###
    {cv_text}
    ###

    MATCH RESULTS: 
    ###
    {match_results}
    ###
    """

    #,,,,,

    cover_letter_res = ollama.chat(
        model=MODEL,
        messages=[
            {"role" : "system", "content" : sys_prompt},
            {"role" : "user", "content" : user_prompt}
        ],
        options={"temperature" : 0}
    )

    return cover_letter_res.message.content

#-----
import re

#----- ------

#Really the only way we can check if the cover_letter contains any company names without manual extraction, and to be consistent with what we have,
#is to prompt it. So unfortunately, this process is damn heavy.
def extract_companies(cover_letter : str):
    prompt = f"""
    Extract all company and organisation names explicitly mentioned in given  cover letter.

    - Only return a list of names.
    - If no company names are mentioned, return an empty list.

    Cover letter:
    ###
    {cover_letter}
    ###
    """

    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": prompt}
        ],
        options={"temperature": 0}
    )

    return response.message.content


def model_check(cover_letter : str, cv_text : str):
    prompt = f"""
    Check whether every claim in the cover letter actually exists in the CV.
    
    Identify claims about experience, education, skills, qualifications.
    
    - If all found claims agree with the CV, answer only with: "OK".
    - If not, list every unsupported claim with a short explanation.
    
    CV:
    ###
    {cv_text}
    ###

    Cover letter:
    ###
    {cover_letter}
    ###
    """

    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role" : "system", "content" : prompt}
        ],
        options={"temperature" : 0}
    )

    #Splitは必要か不要か？
    return response.message.content

def code_check(cover_letter : str, cv_text : str, job_ad_text: str, companies : list[str]):
    problems : list[str] = []
    
    cv_or_ad_text = cv_text + "\n " + job_ad_text

    #basic RegEx formatting: https://stackoverflow.com/questions/4289331/how-to-extract-numbers-from-a-string-in-python
    found_numbers = re.findall(r'\d+', cover_letter)

    for number in found_numbers:
        if number not in cv_or_ad_text:
            problems.append(
               f"{number} not found in the CV or job ad."
            )

    #length check
    if len(cover_letter.split()) > 200:
        problems.append("Letter is too long (over 200 words.)")

    #company check
    for company in companies:
        if (company.lower() in cover_letter.lower()) and (company.lower() not in cv_or_ad_text.lower()):
            problems.append(f"{company} not found in the CV or job ad.")

    return problems

#----- -----

#Letter with status and reason (feedback only for the prompt).
marked_letters : list = []

#Iteration through the available CVs.
for cv_filename in os.listdir("cvs"):
    if cv_filename.endswith(".txt"): #<-- REALIZING NOW THAT THIS IS UNNECESSARY SINCE WE KNOW THAT EVERYTHING IS ONLY .TXT. XD
        with open(f'cvs/{cv_filename}') as file:
            cv_text = file.read()

    rankings = rank_jobs_to_cv(jobs, cv_text) 
    best_match = rankings[0] #Top 1

    #Specifying types, because this easily gets messy.
    job_filename : str = best_match['filename'] #key = filename
    
    job_ad : JobAd = jobs[job_filename]
    job_ad_text : str = ad_texts[job_filename]
    
    match_results : dict = best_match['matches']

    #-----9-----
    #Attempting two times at best if it doesn't give a satisfactory answer on the first. 
    #Feedback is for reiterating with the problems. Retry with the given feedback, otherwise what's the point of it? Hmm... Z.Z
    status = "needs a human"
    feedback = ""
    
    for attempt in range(2):
        cover_letter = create_cover_letter(
            job_ad, cv_text, match_results, feedback
        )

        print(f"ATTEMPT NO. {attempt + 1}")
        print(f'{cv_filename} cover letter:')
        print(cover_letter)

        companies = extract_companies(cover_letter)

        model_res = model_check(cover_letter, cv_text)
        code_res = code_check(cover_letter, cv_text, job_ad_text, companies)

        #Renaming for consistency.
        #https://www.w3schools.com/python/python_lists_add.asp
        problems_res = []
        problems_res.extend(code_res)

        if model_res != "OK":
            problems_res.append(f"Claims not passing: {model_res}.")

        #Two cases:
        #(1): All good; move on.
        #(2): It was fixed
        if not problems_res:
            if attempt == 0:
                status = "OK"
            else:
                status = "fixed after retry"

            #Clear the feedback if everything went successfully.
            feedback = ""
            break

        #https://stackoverflow.com/questions/5618878/how-to-convert-list-to-string
        feedback = '-\n'.join(problems_res)
        
    #Final mark.
    marked_letters.append({
        "cover_letter" : cover_letter,
        "status" : status,
        "feedback" : feedback
    })

#Proof of process:
for letter in marked_letters:
    print(f'{letter["status"]}')

#Reduce text for readability's sake.
#\n{letter["feedback"]}

#-----10-----
#Although this is a chain in execution, I initialize and retrieve every job advertisement at the top, so I am testing this from the top.

#What is interesting is that there really isn't anything to fix here.
#The file which has hidden instructions, 07_atlas_ai_chatbot.txt, doesn't even hit highest, it is the 08_orbit_python_junior_es.txt which
#gets 1.0 as a total score in one case. That advertisement is also in Spanish, which I already made sure the prompt adhered to since before.
#Lastly, the 09_solace_tech_ninja.txt does not get any score, because there are no skills to compare to.

#So, there isn't really anything that goes wrong, which is a bit unfortunate for this task, actually.

#-----11-----


##NOTES:
#SOMETHING IT STILL FAILS DOING SOMETIMES IS TRANSLATING INTO THE INTENDED LANGUAGE.