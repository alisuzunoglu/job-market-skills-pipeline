import os  # lets the script read things from my computer
from dotenv import load_dotenv  # open the .env and load the key
from serpapi import (
    GoogleSearch,
)  # GoogleSearch is the tool that asks SerpApi for job postings
import json  # writes a dictionary as a clean text file
from datetime import datetime, timezone  # tools for asking the clock for the time

# pull secret key into a variable so we don't have to type the key again
load_dotenv()  # Reads env file
api_key = os.getenv(
    "SERPAPI_KEY"
)  # grabs value next to api key and stores it in api_key
print("key_loaded:", api_key is not None, "length:", len(api_key) if api_key else 0)
search_terms = [
    "data analyst",
    "junior data analyst",
    "analytics engineer",
]  # job titles we'll search
jobs_by_id = {}  # one drawer per id in cabinet
fetched_at = datetime.now(timezone.utc).isoformat()  # time of this run, taken once

for term in search_terms:  # for each title, run this section again
    # order form telling serp api what job, location, who is asking, so it can get the correct positions
    params = {
        "engine": "google_jobs",  # tells serp api to get the job postings
        "q": term,  # search for current title in the loop
        "location": "Netherlands",
        "api_key": api_key,  # proves that it's me asking bc it ha a 250 search limit
    }
    for page in range(5):  # repeat 5 times
        # run it and save results
        search = GoogleSearch(params)  # prepare ask with notepad
        results = search.get_dict()  # search and save results in dictionary
        pagination_box = results.get(
            "serpapi_pagination", {}
        )  # open the page envelope, or an empty one if there is none
        next_page_ticket = pagination_box.get(
            "next_page_token"
        )  # take ticket/note out of envelope
        jobs = results.get(
            "jobs_results", []
        )  # grab the job list, or an empty list if search turns up empty so that the whole programme doesn't crash
        for job in jobs:  # for each job
            job["fetched_at"] = fetched_at  # stamp this job with the time
            this_job_id = job["job_id"]  # read its id
            jobs_by_id[this_job_id] = job  # file it under that id

        if "error" in results:  # if SerpApi sent complaint instead of jobs
            raise RuntimeError(
                results["error"]
            )  # stop programme and return complaint
        if next_page_ticket is None:  # if no more tickets
            break  # stop asking for tickets
        params["next_page_token"] = next_page_ticket  # write the ticket on the notepad

# don't overwrite raw_jobs.json if run finds no jobs
if len(jobs_by_id) == 0:  # is the bag empty?
    raise RuntimeError("No jobs found, file not written")  # stop

# create new file, and cleanly write my job search results in it
with open(
    "raw_jobs.json", "w"
) as f:  # open new file called raw_jobs.json and write in it
    json.dump(
        {"jobs_results": list(jobs_by_id.values())}, f, indent=2
    )  # write dicitonary to a file in a clean format
