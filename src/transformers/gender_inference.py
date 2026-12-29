import pandas as pd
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

class GenderInferenceTransformer:
    def __init__(self):
        """Initialize with a database instance."""
        try:
            self.db = Database()
        except Exception as e:
            logger.error(f"Error initializing Database in GenderInferenceTransformer: {e}")
            raise e
        
    def transform(self, df):
        try:
            # Fetch gender mappings from the genders table
            logging.info("Fetching data to infere gender.")
            gender_data = self.db.query("SELECT given_name, gender FROM genders")
            gender_map = {row[0].title(): row[1] for row in gender_data}

            # Infer gender and gender_code
            df['gender'] = df['first_name'].map(lambda x: gender_map.get(x, None))
            df['gender_code'] = df['gender'].map(lambda x: 'M' if x == 'Male' else 'F' if x == 'Female' else None)

            return df
        except Exception as e:
            logger.error(f"Error in GenderInferenceTransformer: {e}")
            raise e