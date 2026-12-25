# Retail Data Platform

A portfolio adaptation of my **[IBM Data Engineering Capstone Project](https://www.coursera.org/learn/data-enginering-capstone-project/)** on Coursera. The case study follows SoftCart, a fictional online retailer.

How do you load new orders twice without counting them twice? The [incremental loader](module5_etl/automation.py) reads sales in ID order, remembers progress through the highest ID in PostgreSQL and rejects duplicate keys. The [tests](tests/test_workflows.py) replay a batch and run the full import a second time.

The other components cover product catalog queries, warehouse reporting, scheduled log processing and Spark analytics. They run independently. All sample records in this repository are synthetic.

## Try it locally

With Python 3.10 or later, run the following from the repository root.

```sh
python -m unittest discover -s tests -v
```

Four checks exercise the incremental queries with an in-memory SQLite adapter. They cover gaps in IDs, pagination, duplicate batches and invalid batch sizes. Two checks use Bash, cut, awk and tar to run the shell commands from the Airflow DAG. They skip if the utilities are unavailable. The tests require no credentials or running database servers.

To run the Spark notebook with Docker Compose, use the following commands.

```sh
cd module6_spark
docker compose run --rm spark
```

The first run downloads the PySpark 4.0.1 image. The [notebook](module6_spark/work/final/module6_spark_final.ipynb) cleans 15 sample searches, counts 14 valid entries and ranks `usb hub` first with four searches. The runner writes an executed notebook and report to an ignored results directory.

## Components

| Component | Implementation | What to inspect |
| --- | --- | --- |
| Sales | [MySQL schema](mysql/schema.sql) and [Bash export](mysql/datadump.sh) | Indexed timestamps, price and quantity checks, and a consistent snapshot |
| Product catalog | [MongoDB script](mongodb/catalog.js) | Upserts, a compound index and average screen size by product type |
| Incremental load | [Python ETL](module5_etl/automation.py) | Parameterized queries, bounded batches and conflict handling |
| Warehouse | [PostgreSQL star schema](warehouse/staging.sql) and [reports](warehouse/reporting.sql) | Four dimensions, grouping sets, rollups, cubes and a materialized view |
| Web logs | [Airflow DAG](module5_airflow/dags/process_web_log.py) | A daily extract, filter and archive job |
| Analytics | [PySpark notebook](module6_spark/work/final/module6_spark_final.ipynb) | Search rankings, model persistence and a prediction check |

## Database walkthrough

Use fresh local demo databases for the setup scripts.

1. Run [mysql/schema.sql](mysql/schema.sql) in MySQL 8. It creates `retail_demo` and inserts three fictional purchases.
2. Create a PostgreSQL database named `retail_demo`. Run [warehouse/etl_target.sql](warehouse/etl_target.sql) in it. The target stores the sale ID, product, customer and quantity.
3. Give the MySQL account read access to the source and the PostgreSQL account read and insert access to the target. Configure the connection settings below, then run the loader twice.

```sh
python -m pip install -r module5_etl/requirements.txt
python module5_etl/automation.py
python module5_etl/automation.py
```

| Connection | Host | Port | User | Password |
| --- | --- | --- | --- | --- |
| MySQL | `MYSQL_HOST` (localhost) | `MYSQL_PORT` (3306) | `MYSQL_USER` (etl_user) | `MYSQL_PASSWORD` or prompt |
| PostgreSQL | `PGHOST` (localhost) | `PGPORT` (5432) | `PGUSER` (postgres) | `PGPASSWORD` or prompt |

An empty target should receive three rows on the first run and zero on the second. This method assumes positive IDs that become visible in increasing order. Corrections, deletions and late arrivals below the watermark need separate reconciliation.

For the independent reporting example, run [warehouse/staging.sql](warehouse/staging.sql) once, then [warehouse/reporting.sql](warehouse/reporting.sql). A four-order sample produces total revenue of **251.60** and mean order value of **62.90**. Both the country totals and the annual rollup reconcile to the same grand total.

For the catalog example, run `mongosh --file mongodb/catalog.js` against a local demo server. The script creates sample documents in `retail_demo.portfolio_catalog`.

## Daily web log job

Deploy the DAG in Airflow 3 with the standard provider. Set `WEB_LOG_DIR` on the DAG processor to an absolute directory shared by workers. It defaults to `/opt/airflow/data/weblogs`. Supply `accesslog.txt` with one space-delimited IP address at the start of each line.

Set `WEB_LOG_EXCLUDE_IP` on workers to the monitoring address, which defaults to `192.0.2.10`. Unpause `process_web_log` after discovery. Each run replaces the previous archive. If every request came from the monitor, the archive contains a valid empty text file.

## Project context

IBM provided the SoftCart scenario and a pretrained sales model for the original coursework. This public adaptation uses generated examples, a configurable IP filter and a local regression model trained on six fictional annual observations. Its prediction demonstrates that a saved model reloads correctly. Search rankings are a separate analysis.

The original course datasets, model files, assessment responses, screenshots and local credentials are excluded. This is a learner project and has no official IBM endorsement.
