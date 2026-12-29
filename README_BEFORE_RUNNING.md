# Death Records Data Pipeline

A comprehensive data processing pipeline for death records that transforms, enriches, and stores death certificate data with gender inference and age calculations.

## Overview

This project processes death records data through a series of transformations and stores the results in a MySQL database. It includes a REST API for data access and uses Docker Compose for easy deployment.

## Prerequisites

Before running this project, ensure you have the following installed:

- **Docker** (version 20.10 or higher)
- **Docker Compose** (version 2.0 or higher)
- **Git** (for cloning the repository)

### System Requirements
- Minimum 4GB RAM
- 2GB free disk space
- Ports 3306 (MySQL) and 8000 (API) available

## Setup Instructions

### 1. Clone the Repository
```bash
git clone https://github.com/LTVCoHiring/abdelrahman-shawki-tech-challenge.git
cd abdelrahman-shawki-tech-challenge
```

### 2. Verify Docker Installation
```bash
docker --version
docker-compose --version
```

### 3. Build and Start Services
```bash
# Build and start all services (database, pipeline, and API)
docker-compose up --build

# Or run in detached mode
docker-compose up --build -d
```

### 4. Verify Services are Running
```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs pipeline
docker-compose logs api
```

## Execution Instructions

### Single Command Pipeline Execution
```bash
# Run the complete pipeline (database setup + data processing + API)
docker-compose up --build
```

This single command will:
1. Start MySQL database and initialize it with gender lookup data
2. Run the data pipeline to process `data/sample.csv`
3. Start the REST API server on port 8000

### Individual Service Commands

#### Run Only the Pipeline
```bash
# Start database first
docker-compose up db -d

# Wait for database to be ready, then run pipeline
docker-compose up pipeline
```

#### Run Only the API
```bash
# Start database first
docker-compose up db -d

# Start API server
docker-compose up api
```

#### Access the API
Once running, the API will be available at:
- **Base URL**: http://localhost:8000
- **Interactive API docs**: http://localhost:8000/docs
- **Alternative docs**: http://localhost:8000/redoc

## Data Processing Pipeline

The pipeline processes death records through the following transformations:

1. **Age Calculation**: Computes age at death from birth and death dates
2. **Name Capitalization**: Standardizes name formatting
3. **Gender Inference**: Infers gender from first names using a lookup table
4. **Data Upload**: Stores processed data in MySQL database

## Assumptions and Data Handling

### Date Format Assumptions
- **Input Format**: Dates are expected in `YYYY-MM-DD` format
- **Invalid Dates**: Rows with invalid dates will have `age_at_death` set to `-1`
- **Missing Dates**: Missing birth or death dates result in `age_at_death = -1`

### Gender Handling
- **Gender Lookup**: Uses `data/genders.csv` for first name to gender mapping
- **Unmatched Names**: Names not found in the lookup table will have `gender = NULL` and `gender_code = NULL`
- **Case Sensitivity**: First names are case-insensitive (converted to title case for lookup)
- **Gender Codes**: 
  - `M` for Male
  - `F` for Female
  - `NULL` for unknown/unmatched names

### Data Quality
- **Missing Values**: Preserved as-is in the output
- **Data Types**: All transformations maintain original data types except for calculated fields
- **Error Handling**: Pipeline stops on critical errors, logs detailed error messages

## Project Structure

```
abdelrahman-shawki-tech-challenge/
├── api/                          # API implementation
│   ├── python/
│   │   └── api_app.py           # FastAPI application
│   └── golang/                   # Go API (alternative implementation)
├── data/                         # Data files
│   ├── sample.csv               # Input death records data
│   ├── genders.csv              # Gender lookup table
│   └── pipeline.log             # Pipeline execution logs
├── db/                          # Database setup
│   └── init.sql                 # MySQL initialization script
├── src/                         # Source code
│   ├── db/
│   │   └── mysql_db.py          # Database connection and operations
│   ├── transformers/            # Data transformation modules
│   │   ├── age_at_death.py      # Age calculation transformer
│   │   ├── capitalizer.py       # Name capitalization transformer
│   │   └── gender_inference.py  # Gender inference transformer
│   ├── pipeline.py              # Main pipeline orchestration
│   └── uploader.py              # Data upload to database
├── docker-compose.yml           # Multi-service Docker setup
├── Dockerfile                   # Python application container
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Design Decisions

### Architecture
- **Microservices**: Separate containers for database, pipeline, and API
- **Docker Compose**: Simplified deployment and service orchestration
- **Health Checks**: Database health checks ensure proper startup order

### Data Processing
- **Transformers Pattern**: Modular, reusable data transformation components
- **Error Handling**: Comprehensive logging and graceful error handling
- **Database Integration**: Direct MySQL integration for gender lookup

### Technology Choices
- **Python**: Primary language for data processing and API
- **FastAPI**: Modern, fast web framework for the API
- **MySQL**: Relational database for structured data storage
- **Pandas**: Data manipulation and analysis
- **Docker**: Containerization for consistent deployment

### Performance Considerations
- **Batch Processing**: Processes entire dataset in memory
- **Database Connection Pooling**: Efficient database connections
- **Logging**: Comprehensive logging for monitoring and debugging

## API Endpoints

The REST API provides the following endpoints:

- `GET /` - Health check
- `GET /records` - Retrieve all death records
- `GET /records/{record_id}` - Retrieve specific death record
- `GET /docs` - Interactive API documentation

## Troubleshooting

### Common Issues

1. **Port Conflicts**: Ensure ports 3306 and 8000 are available
2. **Docker Issues**: Restart Docker daemon if containers fail to start
3. **Database Connection**: Wait for database health check to pass before running pipeline
4. **Memory Issues**: Increase Docker memory allocation if processing large datasets

### Logs and Debugging
```bash
# View all service logs
docker-compose logs

# View specific service logs
docker-compose logs pipeline
docker-compose logs api
docker-compose logs db

# Follow logs in real-time
docker-compose logs -f pipeline
```

### Cleanup
```bash
# Stop and remove containers
docker-compose down

# Remove containers and volumes
docker-compose down -v

# Remove containers, volumes, and images
docker-compose down -v --rmi all
```

## Development

### Local Development Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Set environment variables
export PYTHONPATH=/path/to/project

# Run pipeline locally (requires MySQL running)
python src/pipeline.py

# Run API locally
uvicorn api.python.api_app:app --reload
```

### Adding New Transformers
1. Create new transformer class in `src/transformers/`
2. Implement `transform(df)` method
3. Add transformer to pipeline in `src/pipeline.py`
4. Update tests and documentation

## Challenge Notes

For some notes and observations during the development of this challenge, see:
[Challenge Development Notes](https://docs.google.com/document/d/1njBvbbTy8mbXeXppdMUdhtDLCWWukDpXj8bDfriqfYI/edit?usp=sharing)

## License

This project is part of the LTV Co hiring challenge.
