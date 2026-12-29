# Technical Recruiting Challenge: Data Pipeline & API Development

## Overview

This challenge tests your ability to build a complete data pipeline that processes CSV data, applies transformations, and loads it into a database. You'll also have the opportunity to build a REST API to query the processed data.

## Challenge Description

You are given two CSV files:
- `sample.csv` - Contains 90 death records with various fields
- `genders.csv` - Contains 50 given names mapped to their genders

Your task is to build a data pipeline that processes the death records, applies several transformations, and loads the results into a MySQL database.

## Requirements

### 1. Database Setup
- Create a Docker container with MySQL database
- The database should have a `genders` table populated with data from `genders.csv`
- Use the CSV as seed data to populate this table

### 2. Data Transformers

#### Age at Death Transformer
- Create a transformer that calculates `age_at_death`
- The new column should be named `age_at_death`
- Calculate age based on `birth_date` and `death_date` fields

#### Capitalizer Transformer
- Transform uppercase names to mixed case with first letter capitalized
- Transform the following fields: `first_name`, `middle_name`, `last_name`
- No new columns - transform the existing ones in place
- Example: "CHARLES" → "Charles", "ELIZABETH" → "Elizabeth"

#### Gender Inference Transformer
- Use the `genders` table created in step 1 to infer gender
- Create a new column `gender` (Male/Female)
- Create a new column `gender_code` (M/F)
- Match based on the `first_name` field

### 3. Data Uploader
- Create an uploader to load the resulting CSV to a local containerized MySQL database
- The final table should be named `processed_death_records`

## Deliverables

### 1. Docker Compose Configuration
- Docker Compose file with MySQL initialization
- Should load the genders table from CSV seed data
- Should create the final table for processed records
- All database operations should be automated via init scripts

### 2. Python Code
- **Transformers**: Implement all three transformers as separate classes/modules
- **Uploader**: Implement database upload functionality
- **Pipeline**: Create a main execution script that runs all transformations and upload in sequence

### 3. Execution Requirements
- Provide a single command/script to execute all transformations and upload
- Follow Python best practices
- The pipeline should generate and preserve the final processed CSV file (not required to be uploaded into GitHub)
- All code should be executable within a separate Docker container (database and pipeline run on separate Docker containers)

## Technical Specifications

### Input Files
- `sample.csv` - 90 death records
- `genders.csv` - 50 name-to-gender mappings

### Expected Output
The final processed CSV should contain all original columns plus:
- `age_at_death` (calculated)
- `gender` (Male/Female)
- `gender_code` (M/F)
- Names in proper case (first letter capitalized)

## Extra Points (Optional)

### API Development
Develop a simple REST API with 2 endpoints:

1. **Get Record by ID**
   - Endpoint: `GET /records/{id}`
   - Returns a specific record by its record_id

2. **Get Records with Filtering and Pagination**
   - Endpoint: `GET /records`
   - Accept JSON payload for filtering
   - Implement pagination
   - Example filters: by state, county, gender, age range, date range

### Bonus: Golang Implementation
- Implement the API using Golang with Gin framework
- Follow Go best practices and conventions

## Important Note on AI Tool Usage

Candidates are welcome to use AI tools (e.g., ChatGPT, GitHub Copilot, etc.) to assist with writing or generating code as part of completing this challenge. However, if your submission is approved, the **next step will be a live technical interview**. During this session:

- You will be expected to **explain your code design and decisions**.
- You will be asked to make **live modifications or additions to the codebase**.
- **AI tools will be permitted during the live session**, but you must demonstrate your own understanding and ability to work through the code.

This is intended to ensure that you fully grasp the implementation you submit and can build upon it independently.


## Getting Started

1. Clone this repository
2. Review the provided CSV files
3. Set up your development environment
4. Implement the requirements step by step
5. Test your solution thoroughly
6. Document your approach and any assumptions

### **Version Control & Submission Process**
We expect the candidate to submit their changes through a pull request (PR) process. Do **not** push any changes directly to the `main` branch.  

## Submission

Please provide:
1. Complete source code
2. Docker Compose ilef
3. README with setup and execution instructions
4. Any additional documentation or notes

## Questions?

If you have any questions about the requirements, please ask for clarification. Good luck!
