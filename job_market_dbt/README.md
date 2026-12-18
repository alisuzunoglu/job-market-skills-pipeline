# job_market_dbt

This folder holds the dbt project for the job-market-skills-pipeline. It runs four tests on the `jobs_latest` view in BigQuery: `title`, `company_name`, and `job_id` are never empty, and `job_id` is unique.

To run them, load the data and create your `profiles.yml` as described in the README, then run `dbt test` from this folder. A passing run ends with PASS=4.