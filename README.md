# Understanding Flight Delays in the US

MIS 46700 - Big Data and Cloud Computing  
Purdue University | Fall 2026

## Team Members
- Akhand Bindra
- Sameer Vasudeva

## Project Overview

This project aims to understand flight delays in the United States using a cloud-based big data analytics solution. The goal is to help airline operations teams identify problematic airports, routes, and departure times, understand the causes of delays, and make better operational decisions.

## Dataset

We are using the Airline On-Time Performance dataset published by the Bureau of Transportation Statistics (BTS).

- Time period: January–December 2025
- Data format: CSV
- Data type: Structured
- Granularity: Individual domestic flights
- Source: https://www.transtats.bts.gov/

## Analytical Objectives

1. Identify airports, routes, and departure hours with poor on-time performance.
2. Understand the major causes of flight delays.
3. Examine how flight delays accumulate throughout the day.
4. Analyze cancellation and diversion rates separately.
5. Predict whether a flight will arrive at least 15 minutes late.

## System Architecture

![System Architecture](docs/architecture.png)

## Technologies

| Technology | Purpose |
|---|---|
| Amazon S3 | Raw and processed data storage |
| AWS Glue and PySpark | Data cleaning and transformation |
| AWS Glue Data Catalog | Table and schema management |
| Amazon Athena | SQL-based business analytics |
| Amazon DynamoDB | Route performance scorecards |
| Spark MLlib | Flight delay prediction |

## Data Processing

The pipeline distinguishes between arrival and departure delays. Missing delay cause fields are handled based on arrival performance. Cancelled and diverted flights are treated separately when calculating performance metrics.

Processed data will be stored in Parquet format and partitioned by year and month.

## Repository Structure

- `glue_jobs/` - PySpark data processing scripts
- `sql/` - Athena analytical queries
- `ml/` - Machine learning implementation
- `dynamodb/` - NoSQL implementation
- `docs/` - Architecture diagram and project documentation

## Project Status

- [x] Business problem and dataset selection
- [x] Initial project proposal
- [x] System architecture design
- [x] GitHub repository setup
- [ ] Data ingestion and processing
- [ ] Athena SQL analytics
- [ ] DynamoDB implementation
- [ ] Spark MLlib model
- [ ] Business insights and visualizations
- [ ] Final report and presentation

## Project Milestones

- November 25, 2026 - Project Proposal
- December 2, 2026 - Technical Checkpoint
- December 9, 2026 - Final Project Submission
