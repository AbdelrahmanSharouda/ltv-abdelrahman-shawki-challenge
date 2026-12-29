import pandas as pd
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

class AgeAtDeathTransformer:
    def transform(self, df):
        try:
            logging.info("Calculating age at death.")
            # Ensure date columns are in datetime format
            df['birth_date'] = pd.to_datetime(df['birth_date'], errors='coerce')
            df['death_date'] = pd.to_datetime(df['death_date'], errors='coerce')

            # Calculate age at death
            df['age_at_death'] = (df['death_date'] - df['birth_date']).dt.days // 365
            df['age_at_death'] = df['age_at_death'].fillna(-1).astype(int)
            return df
        
        except Exception as e:
            logging.error(f"Error in AgeAtDeathTransformer: {e}")
            raise e