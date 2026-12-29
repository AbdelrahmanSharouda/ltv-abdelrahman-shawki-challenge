from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
from pydantic import BaseModel
from datetime import date
import sys
import os
import logging

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../src'))

from db.mysql_db import Database

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data/pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Death Records API",
    description="API for querying processed death records",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class RecordResponse(BaseModel):
    record_id: int
    first_name: str
    middle_name: Optional[str]
    last_name: str
    birth_date: str
    death_date: str
    age_at_death: int
    gender: str
    gender_code: str
    state: str
    county: str

class FilterRequest(BaseModel):
    state: Optional[str] = None
    county: Optional[str] = None
    gender: Optional[str] = None
    min_age: Optional[int] = None
    max_age: Optional[int] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None

class PaginatedResponse(BaseModel):
    records: List[RecordResponse]
    total: int
    page: int
    limit: int
    total_pages: int

# Dependency to get database connection
def get_database():
    return Database()

def build_where_clause_and_params(filters: dict) -> tuple[list[str], list]:
    """
    Build WHERE clause conditions and parameters using hash map approach.
    
    Args:
        filters: Dictionary containing filter parameters
        
    Returns:
        Tuple of (where_conditions, params)
    """
    # Hash map defining filter configurations
    
    filter_config = {
        'state': {
            'condition': 'state = %s',
            'processor': lambda x: x.strip() if x else None
        },
        'county': {
            'condition': 'county = %s',
            'processor': lambda x: x.strip() if x else None
        },
        'gender': {
            'condition': 'gender = %s',
            'processor': lambda x: (
                {'M': 'Male', 'F': 'Female', 'm': 'Male', 'f': 'Female'}.get(x.strip(), x.strip())
            ) if x else None
        },
        'min_age': {
            'condition': 'age_at_death >= %s',
            'processor': lambda x: x if x is not None else None
        },
        'max_age': {
            'condition': 'age_at_death <= %s',
            'processor': lambda x: x if x is not None else None
        },
        'start_date': {
            'condition': 'death_date >= %s',
            'processor': lambda x: x if x else None
        },
        'end_date': {
            'condition': 'death_date <= %s',
            'processor': lambda x: x if x else None
        }
    }
    
    where_conditions = []
    params = []
    
    # Process each filter using the hash map
    for filter_key, config in filter_config.items():
        if filter_key in filters:
            processed_value = config['processor'](filters[filter_key])
            if processed_value is not None:
                where_conditions.append(config['condition'])
                params.append(processed_value)
    
    return where_conditions, params

@app.get("/")
async def root():
    return {"message": "Death Records API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    logger.info("Health check requested")
    try:
        db = get_database()
        db.query("SELECT 1")
        logger.info("Health check successful - database connected")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail=f"Database connection failed: {str(e)}")

@app.get("/records/{record_id}", response_model=RecordResponse)
async def get_record_by_id(record_id: int, db: Database = Depends(get_database)):
    """Fetch a record by record_id"""
    logger.info(f"Requesting record with ID: {record_id}")
    try:
        query = """
        SELECT record_id, first_name, middle_name, last_name, birth_date, 
               death_date, age_at_death, gender, gender_code, state, county
        FROM processed_death_records 
        WHERE record_id = %s
        """
        result = db.query(query, (record_id,))
        
        if not result:
            logger.warning(f"Record with ID {record_id} not found")
            raise HTTPException(status_code=404, detail=f"Record with ID {record_id} not found")
        
        record = result[0]
        logger.info(f"Successfully retrieved record with ID: {record_id}")
        return RecordResponse(
            record_id=record[0],
            first_name=record[1],
            middle_name=record[2],
            last_name=record[3],
            birth_date=str(record[4]),
            death_date=str(record[5]),
            age_at_death=record[6],
            gender=record[7],
            gender_code=record[8],
            state=record[9],
            county=record[10]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving record {record_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/records", response_model=PaginatedResponse)
async def get_records(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    limit: int = Query(10, ge=1, le=100, description="Number of records per page"),
    state: Optional[str] = Query(None, description="Filter by state"),
    county: Optional[str] = Query(None, description="Filter by county"),
    gender: Optional[str] = Query(None, description="Filter by gender (Male/Female)"),
    min_age: Optional[int] = Query(None, ge=0, description="Minimum age at death"),
    max_age: Optional[int] = Query(None, ge=0, description="Maximum age at death"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    db: Database = Depends(get_database),
    order_by: Optional[str] = Query(None, description="Order by column"),
    order_type: Optional[str] = Query(None, description="Order type (ASC/DESC)")
):
    """Get records with filtering and pagination"""
    logger.info(f"Requesting records - page: {page}, limit: {limit}, filters: state={state}, county={county}, gender={gender}, min_age={min_age}, max_age={max_age}, start_date={start_date}, end_date={end_date}, order_by={order_by}, order_type={order_type}")
    try:
        # Build filters dictionary
        filters = {
            'state': state,
            'county': county,
            'gender': gender,
            'min_age': min_age,
            'max_age': max_age,
            'start_date': start_date,
            'end_date': end_date
        }
        
        # Build the WHERE clause dynamically using hash map approach
        where_conditions, params = build_where_clause_and_params(filters)
        
        if not order_by:
            order_by = 'record_id'
        
        if not order_type:
            order_type = 'ASC'
        
        where_clause = " AND ".join(where_conditions) if where_conditions else "1=1"
        
        # Get total count
        count_query = f"SELECT COUNT(*) FROM processed_death_records WHERE {where_clause}"
        total_result = db.query(count_query, params)
        total = total_result[0][0] if total_result else 0
        
        # Calculate pagination
        offset = (page - 1) * limit
        total_pages = (total + limit - 1) // limit
        
        # Get paginated results
        query = f"""
        SELECT record_id, first_name, middle_name, last_name, birth_date, 
               death_date, age_at_death, gender, gender_code, state, county
        FROM processed_death_records 
        WHERE {where_clause}
        ORDER BY {order_by} {order_type}
        LIMIT %s OFFSET %s
        """
        params.extend([limit, offset])
        results = db.query(query, params)
        
        records = []
        for record in results:
            records.append(RecordResponse(
                record_id=record[0],
                first_name=record[1],
                middle_name=record[2],
                last_name=record[3],
                birth_date=str(record[4]),
                death_date=str(record[5]),
                age_at_death=record[6],
                gender=record[7],
                gender_code=record[8],
                state=record[9],
                county=record[10]
            ))
        
        logger.info(f"Successfully retrieved {len(records)} records (page {page}/{total_pages}, total: {total})")
        return PaginatedResponse(
            records=records,
            total=total,
            page=page,
            limit=limit,
            total_pages=total_pages
        )
        
    except Exception as e:
        logger.error(f"Error retrieving records: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
