# job-market-skills-pipeline

A data pipeline that collects job postings from Google Jobs (through the SerpApi service), stores them in BigQuery, and checks them with dbt tests.

## How it works

```
SerpApi -> fetch_jobs.py -> raw_jobs.json -> load_to_bigquery.py -> jobs table -> jobs_latest view -> dbt tests
```

## Prerequisites

Before you begin, you need:

- Python 3.12 (tested version)
- A free SerpApi account and API key
- A Google Cloud project with a BigQuery dataset named `job_market`
- The Google Cloud CLI, signed in with `gcloud auth application-default login`

dbt and the load script use your own Google login, so no key file is needed.

## Run it

The commands below are for Windows PowerShell.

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
If it worked, a file named `raw_jobs.json` appears in the project folder. Each run uses up to 15 of your 250 free SerpApi searches (3 search terms × 5 pages).

8. Load the postings into BigQuery:

Before you run it, open `load_to_bigquery.py` and replace `platinum-tracer-484213-j4` with your own project ID in both places.

```
python load_to_bigquery.py
```
If it worked, the script prints a success message, and the table `jobs` in your `job_market` dataset holds the postings from every run.

9. Create the `jobs_latest` view, which shows every posting once, with its newest row:

Open `create_view.sql` and replace `platinum-tracer-484213-j4` with your own project ID in both places. Then paste the file's contents into the BigQuery console query editor and click **Run**.

If it worked, `jobs_latest` appears under `job_market` in the BigQuery sidebar.

10. Create the file `profiles.yml` in the folder `C:\Users\YourName\.dbt`, replacing `YourName` with your Windows user name.

11. Put this inside the file, and replace `your-project-id` with your own Google Cloud project ID:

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

12. Go into the dbt folder:

```
cd job_market_dbt
```

13. Run the tests:
```
dbt test
```
If it worked, the last lines of the output show `PASS=4`.

## Tests

The project has four dbt tests that check the `jobs_latest` view, which should show every posting once.

The tests check that:

- `title` is never empty
- `company_name` is never empty
- `job_id` is never empty
- `job_id` is unique, so no posting appears twice

To run the tests, follow step 13 in "Run it". A passing run ends with `PASS=4`.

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

This is version 1.1 of the project. It holds snapshots of what Google Jobs returned on each run, so it shows those days and not the job market as a whole.

The table stores the postings as they were published, but it does not pull out the skills they mention.

Each run appends its postings to `jobs`, so the table keeps history. The same posting can appear in several runs, and SQL removes duplicates when reading.

The repository also contains `load_to_duckdb.py`, an early experiment that loads the same postings into a DuckDB file. It is optional and not part of the pipeline above.

The Sandbox deletes tables and views after 60 days, so the tables and the view must be recreated after that.

## What I learned

A pipeline should give correct results when it runs more than once. My first version added rows every time I loaded the data, so running the load twice gave me duplicate postings. I now keep every load, because each row records when it was collected (`fetched_at`), and I remove duplicates when reading, using `job_id` and keeping the newest row. Running the load twice still adds the rows twice to `jobs`, but the `jobs_latest` view shows each posting once.

A pipeline should stop with an error instead of carrying on. A typo in the key name `jobs_results` made the script find no postings, and it finished without any error. dbt tests pass on an empty table, so the failure would have gone unnoticed. Now the script stops with an error if it sees no postings.

## Design decisions

**Loading data into BigQuery**

- The script appends each new batch of jobs to the `jobs` table (WRITE_APPEND), so old data is never erased.
- Since the same job may appear in more than one batch, duplicates are removed in SQL when reading, using `job_id` and keeping the newest `fetched_at`.
- Appending keeps the full history, but the table grows with every run and holds repeated copies of the same posting. This is fine at this size, because the free Sandbox allows 10 GiB and this table is far below that.
- At a larger scale, I would use an incremental dbt model with the `merge` strategy and `job_id` as the unique key, which inserts new postings and updates existing ones. I didn't use it for this project, as the free Sandbox in BigQuery blocks DML statements like `INSERT` and `MERGE`.