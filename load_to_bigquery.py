import json # imports our json flies back in
from google.cloud import bigquery # lets us create and query our database
import pandas as pd # turns plain list into table bigquery can read

# open and pull job listings
with open("raw_jobs.json", "r") as f: # safely open raw_jobs.json, for reading only
    data = json.load(f) # load file into a variable called data

    jobs = data["jobs_results"] # open the data drawer, find sticky note labelled job results, and add onyl that into a new variable called data 
    df = pd.DataFrame(jobs) # turn list of jbs into table shaped verison bigquery can read

    # connect to big query and send table there
    client = bigquery.Client(project = "platinum-tracer-484213-j4") # connect to bigquery and create new project the project you already made
    table_id = "platinum-tracer-484213-j4.job_market.jobs" # full adress of the table
    job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE") # tell BigQuery to empty table before loading our new data 
    job = client.load_table_from_dataframe(df, table_id, job_config=job_config) # send table to bigquery
    job.result() # wait for job to finish
    print("Loaded", job.output_rows, "rows into", table_id) # print how many rows were added to the table
    

  