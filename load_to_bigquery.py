import json # imports our json files back in
from google.cloud import bigquery # lets us create and query our database
import pandas as pd # turns plain list into table bigquery can read

# open and pull job listings
with open("raw_jobs.json", "r") as f: # safely open raw_jobs.json, for reading only
    data = json.load(f) # load file into a variable called jobs

jobs = data["jobs_results"] # open the data drawer, find sticky note labelled job results, and add only that into a new variable called data
if not jobs:
    raise ValueError("No postings found in raw_jobs.json") 
df = pd.DataFrame(jobs) # turn list of jobs into table shaped version bigquery can read

# Every run adds rows to jobs. Duplicates are removed later in SQL.
# connect to BigQuery and send table there
client = bigquery.Client(project = "platinum-tracer-484213-j4") # connect to my existing bigquery project 
table_id = "platinum-tracer-484213-j4.job_market.jobs" # full address of the table
job_config = bigquery.LoadJobConfig(write_disposition="WRITE_APPEND") # add new rows to the end of the table.
job = client.load_table_from_dataframe(df, table_id, job_config=job_config) # send table to bigquery
job.result() # wait for job to finish
print("Loaded", job.output_rows, "rows into", table_id) # print how many rows were added to the table
   

  