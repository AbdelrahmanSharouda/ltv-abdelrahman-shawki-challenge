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

class CapitalizerTransformer:
    def transform(self, df):
        try:
            # Transform specified fields to title case in place
            logging.info("Applying capitalization transformation.")
            for column in ['first_name', 'middle_name', 'last_name']:
                if column in df.columns:
                    df[column] = df[column].str.title()
            
            return df
        except Exception as e:
            logging.error(f"Error in CapitalizerTransformer: {e}")
            raise e