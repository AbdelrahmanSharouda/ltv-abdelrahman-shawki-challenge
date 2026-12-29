import pandas as pd
import logging
from transformers.age_at_death import AgeAtDeathTransformer
from transformers.capitalizer import CapitalizerTransformer
from transformers.gender_inference import GenderInferenceTransformer
from uploader import DataUploader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data/pipeline.log'),
        logging.StreamHandler()
    ]
)

def run_pipeline():
    logger = logging.getLogger(__name__)
    logger.info("Starting pipeline execution.")

    try:    
        # Load sample.csv
        input_csv = "data/sample.csv"
        logger.info(f"Loading data from {input_csv}.")
        df = pd.read_csv(input_csv)
    except FileNotFoundError as e:
        logger.error(f"Error loading {input_csv}: {e}")
        raise

    try:
        # Apply transformers
        logger.info("Applying transformers.")
        age_transformer = AgeAtDeathTransformer()
        capitalizer = CapitalizerTransformer()
        gender_transformer = GenderInferenceTransformer()
        
        df = age_transformer.transform(df)
        df = capitalizer.transform(df)
        df = gender_transformer.transform(df)
    except Exception as e:
        logger.error(f"Error during transformation: {e}")
        raise e
    
    try:    
        # Upload the transformed data
        logger.info("Uploading transformed data.")
        uploader = DataUploader()
        uploader.upload(df)

        logger.info("Pipeline execution completed.")    
    except Exception as e:
        logger.error(f"Error during upload: {e}")
        raise e
    
if __name__ == "__main__":
    run_pipeline()