import pandas as pd
from sqlalchemy import create_engine
from db.mysql_db import Database
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data/pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DataUploader:
    def __init__(self, output_csv="data/processed_death_records.csv"):
        """Initialize with output CSV path."""
        self.output_csv = output_csv

    def upload(self, df):
        # Save transformed DataFrame to CSV
        logger.info("Starting data upload process.")

        logger.info(f"Saving transformed data to {self.output_csv}.")
        df.to_csv(self.output_csv, index=False)

        # Define the schema for processed_death_records table
        schema = """
        CREATE TABLE IF NOT EXISTS processed_death_records (
            record_id INT PRIMARY KEY,
            first_name VARCHAR(100),
            middle_name VARCHAR(100),
            last_name VARCHAR(100),
            birth_date DATE,
            death_date DATE,
            age_at_death INT,
            gender VARCHAR(10),
            gender_code CHAR(1),
            state VARCHAR(100),
            county VARCHAR(100)
        )
        """
        insert_sql = """
        INSERT INTO processed_death_records (
            record_id, first_name, middle_name, last_name, birth_date, death_date,
            age_at_death, gender, gender_code, state, county
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE record_id = VALUES(record_id)
        """

        # Use Database class to handle the upload
        db = Database()
        try:
            # Create table if it doesn't exist
            logger.info("Creating processed_death_records table if it doesn't exist.")
            db.execute(schema)

            # Prepare data for bulk insert
            logger.info("Preparing data for bulk insert.")
            data_to_insert = [
                tuple(row) for row in df[
                    ['record_id', 'first_name', 'middle_name', 'last_name', 'birth_date',
                     'death_date', 'age_at_death', 'gender', 'gender_code', 'state', 'county']
                ].values
            ]

            # Execute bulk insert
            if data_to_insert:
                logger.info("Performing bulk insert.")
                db.executemany(insert_sql, data_to_insert)
                logger.info(f"Data uploaded to processed_death_records table and saved to {self.output_csv}")
            else:
                logger.warning("No data to upload.")
        except Exception as e:
            logger.error(f"Error during upload: {e}")
            raise

# Extra class for uploading directly from CSV if needed
class DataUploaderCSV:
    def upload_from_csv(self, csv_path, table_name):
        """Upload data from a CSV file to a specified MySQL table."""

        try:
            df = pd.read_csv(csv_path)
            
            db_connection_str = 'mysql+pymysql://root:rootpassword@127.0.0.1:3306/death_records_db'
            db_connection = create_engine(db_connection_str)

            # Upload the DataFrame
            df.to_sql(name=table_name, con=db_connection, if_exists='replace', index=False)
            # 'if_exists' options: 'fail', 'replace', 'append'
            # 'index=False' prevents writing the DataFrame index as a column in the database
        except Exception as e:
            print(f"Error uploading CSV to database: {e}")
            raise e