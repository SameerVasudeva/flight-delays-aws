# Understanding Flight Delays in the US

MIS 46700 - Big Data and Cloud Computing
Purdue University | Fall 2026

## Team Members

- Akhand Bindra
- Sameer Vasudeva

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
| AWS CloudShell | Downloading the data and loading it into S3 |
| AWS Glue and PySpark | Data cleaning and transformation |
| AWS Glue Data Catalog | Table and schema management |
| Amazon Athena | SQL-based business analytics |
| Amazon DynamoDB | Route performance scorecards |
| Spark MLlib | Flight delay prediction |

## Data Processing

The Glue job labels every flight as completed, cancelled, or diverted, so cancelled and diverted flights are kept separate when calculating performance metrics. We keep the separate BTS flags for departure delay (DepDel15) and arrival delay (ArrDel15). BTS only fills the delay cause fields when a flight arrives 15 or more minutes late, so for completed flights a blank cause field is set to zero. The job also adds the scheduled departure hour and a route column.

Processed data is stored in Parquet format and partitioned by year and month.

**Results so far:** the job read 7,001,619 rows and dropped 1 bad row, leaving 7,001,618 (6,879,484 completed, 102,876 cancelled, 19,258 diverted).

## Repository Structure

- `ingestion/` - Script that downloads the BTS data and loads it into S3
- `glue_jobs/` - PySpark data processing scripts
- `sql/` - Athena analytical queries
- `ml/` - Machine learning implementation
- `dynamodb/` - NoSQL implementation
- `docs/` - Architecture diagram and project documents

## How to Reproduce

1. Create an S3 bucket in us-east-1 and change `BUCKET` in `ingestion/download_to_s3.sh` and `glue_jobs/clean_flights.py`.
2. Run `ingestion/download_to_s3.sh` in AWS CloudShell. This loads the 12 monthly CSVs into `s3://<bucket>/raw/flights/`.
3. Create a Glue Spark job with `glue_jobs/clean_flights.py` (we used Glue 6.0 with 2 G.1X workers) and run it. Cleaned Parquet files are written to `s3://<bucket>/curated/flights/`.
4. Create a Glue crawler on `s3://<bucket>/curated/flights/` with the output database `flights_db` and run it. This creates the `flights` table.
5. In Athena, set a query result location in S3, then run the queries in `sql/`.

## Project Status

- [x] Business problem and dataset selection
- [x] Initial project proposal
- [x] System architecture design
- [x] GitHub repository setup
- [x] Data ingestion and processing
- [x] Technical checkpoint
- [ ] Athena SQL analytics (first queries done, business questions in progress)
- [ ] DynamoDB implementation
- [ ] Spark MLlib model
- [ ] Business insights and visualizations
- [ ] Final report and presentation

## Project Milestones

- November 25, 2026 - Project Proposal
- December 4, 2026 - Technical Checkpoint
- December 11, 2026 - Final Project Submission
