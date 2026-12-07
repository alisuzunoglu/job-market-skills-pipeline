import json # imports our json files back in 
import duckdb # lets us create and query our database 
import pandas as pd # turns plain list into a table shaped verison duckdb can read

# open and pull the job listings
with open("raw_jobs.json", "r") as f: # safely open raw_jobs.json, for reading only
    data = json.load(f) # load file into a variable called data


    jobs = data ["jobs_results"] # open the data drawer, find the sticky note labelled jobs_results, and add just that into new variable called jobs
    df = pd.DataFrame(jobs) # turn list of jobs into a table shaped version that duckdb can read

    # create a database table and add the jobs to it
    con = duckdb.connect("jobs.duckdb") # create a new database called jobs.duckdb
    con.execute("CREATE OR REPLACE TABLE jobs AS SELECT * FROM df") # create a new table called jobs and add the jobs to it
    print(con.execute("SELECT title, company_name FROM jobs LIMIT 5").fetchall())
    print(con.execute("SELECT COUNT(*) FROM jobs").fetchall())