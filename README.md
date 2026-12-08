# Understanding Flight Delays in the US

MIS 46700 - Big Data and Cloud Computing
Purdue University | Fall 2026

## Team Members

- Akhand Bindra
- Sameer Vasudeva
- Hussain Alsinan

## Project Overview

This project looks at flight delays in the United States using a cloud-based big data pipeline on AWS. The goal is to help airline operations teams find the airports, routes, and departure times with the most delays, understand what causes them, and make better operational decisions.

## Dataset

We are using the Reporting Carrier On-Time Performance dataset published by the Bureau of Transportation Statistics (BTS).

- Time period: January to December 2025
- Size: 12 monthly CSV files, about 3 GB and 7 million flights
- Data type: Structured
- Granularity: Individual domestic flights
- Source: https://www.transtats.bts.gov/

## Analytical Objectives

1. Identify airports, routes, and departure hours with poor on-time performance.
2. Understand the major causes of flight delays.
3. Examine how flight delays build up throughout the day.
4. Analyze cancellation and diversion rates separately.
5. Predict whether a flight will arrive at least 15 minutes late.

## System Architecture

![Architecture](docs/architecture.png)

## Technologies

| Technology | Purpose |
|---|---|
| Amazon S3 | Raw and processed data storage |
| AWS CloudShell | Downloading the data and loading it into S3 and DynamoDB |
| AWS Glue and PySpark | Data cleaning and transformation |
| AWS Glue Data Catalog | Table and schema management |
| Amazon Athena | SQL analytics and the route summary table |
| Amazon DynamoDB | Route performance scorecards |
| Spark MLlib | Flight delay prediction |

## Data Processing

The Glue job labels every flight as completed, cancelled, or diverted, so cancelled and diverted flights are kept separate when calculating performance metrics. We keep the separate BTS flags for departure delay (DepDel15) and arrival delay (ArrDel15). BTS only fills the delay cause fields when a flight arrives 15 or more minutes late, so for on-time completed flights a blank cause field is set to zero. Late flights with missing causes are flagged in a `missing_cause` column (there were none). The job also adds the scheduled departure hour and a route column.

Processed data is stored in Parquet format and partitioned by year and month. The job read 7,001,619 rows and dropped 1 bad row, leaving 7,001,618 (6,879,484 completed, 102,876 cancelled, 19,258 diverted).

## Key Results

- **Delays build up through the day:** on-time arrivals fall from 91.1% at 5 AM to 67.4% at 7 PM, and the share of delay caused by a late incoming plane rises from about 13% to about 50%.
- **Causes:** late aircraft 39.2%, airline 32.5%, air traffic system 21.9%, weather 6.4%, security 0.1% of delay minutes.
- **Problem hubs:** DFW has a 71.4% on-time departure rate and appears in 7 of the 15 worst routes.
- **Cancellations:** January had the most (88% weather). In November, 54% were due to the air traffic system.
- **DynamoDB:** 116,878 route scorecards (route + airline + month).
- **Model:** logistic regression tested on Oct to Dec (1.7 million flights). AUC 0.637, recall 62.6%, precision 29.9% (22.5% base rate).

## Repository Structure

- `ingestion/` - Script that downloads the BTS data and loads it into S3
- `glue_jobs/` - PySpark cleaning job
- `sql/` - Athena queries (01 to 10), including the summary table
- `dynamodb/` - Glue job that builds the scorecard items, boto3 loader, and an example query
- `ml/` - Spark MLlib model training and evaluation
- `charts/` - Chart script, the Athena result CSVs it uses, and the finished charts
- `docs/` - Architecture diagram and project documents

## How to Reproduce

1. Create an S3 bucket in us-east-1 and change the bucket name in the scripts.
2. Run `ingestion/download_to_s3.sh` in AWS CloudShell. This loads the 12 monthly CSVs into `s3://<bucket>/raw/flights/`.
3. Create a Glue Spark job with `glue_jobs/clean_flights.py` (we used Glue 6.0 with 2 G.1X workers) and run it. Cleaned Parquet files are written to `s3://<bucket>/curated/flights/`.
4. Create a Glue crawler on `s3://<bucket>/curated/flights/` with the output database `flights_db` and run it. This creates the `flights` table.
5. In Athena, set a query result location in S3, then run the queries in `sql/`. Query 09 creates the `route_month_summary` table.
6. Create a DynamoDB table `flight_route_scorecard` (partition key `route`, sort key `carrier_month`, both String, on-demand). Run `dynamodb/load_dynamodb.py` as a Glue job, then run `dynamodb/load_ddb.py` in CloudShell (steps are in the file).
7. Run `ml/train_delay_model.py` as a Glue job. Metrics, results by hour, and the model are saved to `s3://<bucket>/ml/`.
8. Run `charts/make_charts.py` from inside the `charts/` folder to recreate the charts from the CSVs in `charts/csv/`.

## Project Status

- [x] Business problem and dataset selection
- [x] Project proposal
- [x] System architecture design
- [x] GitHub repository setup
- [x] Data ingestion and processing
- [x] Technical checkpoint
- [x] Athena SQL analytics
- [x] DynamoDB implementation
- [x] Spark MLlib model
- [x] Business insights and visualizations
- [x] Final report and presentation

## Project Milestones

- November 25, 2026 - Project Proposal
- December 4, 2026 - Technical Checkpoint
- December 11, 2026 - Final Project Submission
