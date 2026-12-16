# job-market-skills-pipeline

A data pipeline that collects job postings from Google Jobs (through the SerpApi service), stores them in BigQuery, and checks them with dbt tests. 

## How it works

```
SerpApi -> fetch_jobs.py -> raw_jobs.json -> load_to_bigquery.py -> BigQuery -> dbt tests 
```

## Prerequisites

Before you begin, you need:

- Python 3.12 (tested version)
- A free SerpApi account and API key
- A Google Cloud project with a BigQuery dataset named `job_market`
- The Google Cloud CLI, signed in with `gcloud auth application-default login`

dbt and the load script use your own Google login, so no key file is needed.

## Run it


1. Clone the repository: 
```
git clone https://github.com/alisuzunoglu/job-market-skills-pipeline.git
```
2. Go into the project folder:
```
cd job-market-skills-pipeline
```
3. Create a virtual environment:
```
py -3.12 -m venv venv
```
4. Activate it:
```
venv\Scripts\Activate.ps1
```
If it worked, `(venv)` appears at the start of the line.

5. Install the packages:
```
pip install -r requirements.txt
```
The last line of the output starts with "Successfully installed".

6. Copy the example settings file:
```
copy .env.example .env
```
Open `.env` and replace the placeholder with your own SerpApi key.

7. Fetch the job postings:
```
python fetch_jobs.py
```
If it worked, a file named `raw_jobs.json` appears in the project folder.

8. Load the postings into BigQuery:

Before you run it, open load_to_bigquery.py and replace platinum-tracer-484213-j4 with your own project ID in both places. 

```
python load_to_bigquery.py
```
If it worked, the script prints a success message, and the table `jobs` in your `job_market` dataset holds one row per posting.


9. Create the file profiles.yml in the folder `C:\Users\YourName\.dbt`, replacing YourName with your Windows user name. 

Put this inside the file, and replace your-project-id with your own Google Cloud project ID: 

```yaml
job_market_dbt:
  target: dev
  outputs:
    dev:
      type: bigquery
      method: oauth
      project: your-project-id
      dataset: job_market
      location: US


```

10. Go into the dbt folder:


```
cd job_market_dbt
```

11. Run the tests:
``` 
dbt test
```
If it worked, the last lines of the output show `PASS=4`.

## Tests

The project has four dbt tests that check the data after it loads into BigQuery.

The tests check that:

- `title` is never empty
- `company_name` is never empty
- `job_id` is never empty
- `job_id` is unique, so no posting appears twice

To run the tests, follow step 11 in "Run it". A passing run ends with `PASS=4`.

## Troubleshooting

**The load script fails with a login error**

Sign in again with `gcloud auth application-default login`, then run the script again. 

**PowerShell refuses to run `Activate.ps1`** 

Windows blocks script files by default, and this command lets scripts saved on your computer run. 

Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then try step 4 again.

**fetch_jobs.py fails with an error from SerpApi**

SerpApi rejects requests without a valid key, and the script reads that key from your `.env` file.

Open `.env`, check that the key is pasted correctly with no extra spaces, then run `python fetch_jobs.py` again.


## Status and limits

This is version 1 of the project, and it holds a snapshot of one row per posting collected in a single run, so it shows what Google Jobs returned that day and not the job market as a whole. Because the postings were not chosen at random, any pattern found in them describes this snapshot only. 

The table stores the postings as they were published, but it does not pull out the skills they mention. 

Each run replaces the data from the previous run, so the project keeps no history yet.

The repository also contains load_to_duckdb.py, an early experiment that loads the same postings into a DuckDB file. It is optional and not a part of the pipeline above.

## What I learned 

A pipeline must give the same result when it runs twice. My first version added rows every time I loaded the data, so running the load twice gave me duplicate postings. I fixed this by replacing the table on every load, so a rerun always ends with the same data. 

A pipeline should stop with an error instead of carrying on. A typo in the key name `jobs_results` made the script find no postings, and it finished without any error. This matters because dbt tests pass on an empty table, so an empty file would have wiped my good data without any warning. Now the script stops with an error if it sees no postings. 