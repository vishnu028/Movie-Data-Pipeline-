# Movie Data Pipeline

## Overview

This project implements a simple end-to-end data engineering pipeline that ingests movie data from multiple sources, enriches it using an external API, and loads the processed data into a PostgreSQL database for analytical querying.

The pipeline:

Reads movie and rating data from the MovieLens dataset

Enriches movie records using the OMDb API

Handles API rate limits using a local Excel backup strategy

Loads clean, structured data into a relational PostgreSQL schema

Ensures idempotent execution, meaning it can be safely re-run without creating duplicate data

This project simulates a real-world data engineering task where data reliability, fault tolerance, and reproducibility are critical.

---

## Project Structure

movie-data-pipeline/
├── etl.py                  
├── schema.sql             
├── queries.sql             
├── movies.csv         
├── ratings.csv   
├── api_backups/
│   └── movies_api_master.xlsx
└── README.md           
---

## Environment Setup and How to Run

### Prerequisites
- Python 3.9 or higher
- PostgreSQL (PostgreSQL 15+ recommended)
- OMDb API key (free)

---

### Step 1: Install Dependencies

Install the required Python libraries using:

pip install -r requirements.txt

---

### Step 2: Create PostgreSQL Database

Create a PostgreSQL database named:

movie_pipeline

Run the SQL commands in `schema.sql` to create the required tables.

---

### Step 3: Configure Database and API Credentials

Update the following variables in `etl.py`:

DB_USER = "postgres"  
DB_PASS = "<DVVnaidu@123>"  
DB_HOST = "localhost"  
DB_PORT = "5432"  
DB_NAME = "movie_pipeline"  

API_KEY = "<bcd4a90f>"

---

### Step 4: Run the ETL Pipeline

Run the ETL scrippipeline usingt:

python etl.py

Read MovieLens CSV files

Clean movie titles and extract release years

Enrich movies using OMDb API

Fallback to Excel backups if API fails

Load movies and ratings into PostgreSQL tables


After successful execution, the database tables will be populated with cleaned and enriched data.

---

## Database Design (Schema)


The pipeline loads data into the following tables:

movies

Stores enriched movie-level data

ratings

Stores user ratings per movie

genres

Stores unique movie genres

movie_genres

Many-to-many mapping between movies and genres

The schema is normalized to reduce redundancy and support analytical queries efficiently.

## Idempotent Loading Strategy


The pipeline is idempotent, meaning it can be executed multiple times safely.

This is achieved by:

Using if_exists="replace" for fact tables (movies, ratings)

Enforcing primary keys and unique constraints

Deduplicating records before loading

Using Excel-based API backups instead of repeatedly calling external APIs

This ensures:

No duplicate rows

Consistent results on re-runs

Safe recovery from partial failures

## OMDb API Integration & Backup Strategy

API Usage

The OMDb API is used to enrich movies with:

Director

Plot

Box Office earnings

IMDb metadata

Problem: API Rate Limits

OMDb free tier enforces request limits

Continuous API calls cause Request limit reached errors

Solution Implemented

API responses are saved locally in chunked Excel files

All chunks are merged into a master Excel backup

During ETL:

API is tried first

If API fails, data is fetched from Excel backup

This makes the pipeline:

Fault tolerant

Reproducible

Independent of external service availability
---
##  Challenges Faced & Solutions


1. OMDb API Rate Limiting

Problem:
API calls failed after hitting request limits.

Solution:
Implemented chunk-based API calls and stored results locally in Excel for reuse.


2. Duplicate Movie Titles

Problem:
Some movie titles appeared multiple times, causing Pandas assignment errors.

Solution:
Handled duplicates explicitly by selecting a single safe row using .iloc[0].


3. Database Constraint Violations

Problem:
Duplicate genre inserts violated unique constraints.

Solution:
Used idempotent logic and conflict-safe inserts.

## Key Learnings

Designing idempotent pipelines is critical in production systems

External APIs should never be a single point of failure

Local persistence of intermediate data improves reliability

Defensive programming avoids silent data corruption

## Conclusion

This project demonstrates a complete data engineering workflow, from ingestion to analytics, with real-world considerations such as API reliability, database design, and fault tolerance.

It closely reflects the type of challenges faced by data engineers in production environments.