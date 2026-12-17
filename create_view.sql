CREATE OR REPLACE VIEW `platinum-tracer-484213-j4.job_market.jobs_latest` AS 
SELECT *
FROM `platinum-tracer-484213-j4.job_market.jobs`
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY job_id
    ORDER BY fetched_at DESC
) = 1;