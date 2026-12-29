import mysql.connector
from mysql.connector import Error
import time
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

class Database:
    def __init__(self, host="db", user="root", password="rootpassword", database="death_records_db", max_retries=5, retry_delay=5):
        """Initialize database connection parameters."""
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.conn = None
        self.cursor = None
        self.max_retries = max_retries  # Maximum number of retry attempts
        self.retry_delay = retry_delay  # Delay between retries in seconds

    def _get_connection(self):
        """Establish a new database connection."""
        for attempt in range(self.max_retries):
            try:
                logger.info("Connecting to DB.")
                self.conn = mysql.connector.connect(
                    host=self.host,
                    user=self.user,
                    password=self.password,
                    database=self.database
                )
                logger.info("Connected to DB.")
                return self.conn
            except Error as e:
                if attempt < self.max_retries - 1:  # Not the last attempt
                    logger.info(f"Connection failed (attempt {attempt + 1}/{self.max_retries}): {e}. Retrying in {self.retry_delay} seconds...")
                    time.sleep(self.retry_delay)
                else:
                    logger.error(f"Max retries ({self.max_retries}) reached. Last error: {e}")
                    raise

    def query(self, sql, params=None):
        """Execute a query and return results, opening and closing connection."""
        conn = self._get_connection()
        logger.info("Executing query.")
        cursor = conn.cursor()
        try:
            cursor.execute(sql, params or ())
            logger.info("Executed query.")
            return cursor.fetchall()
        except Error as e:
            logger.error("Error Executing query.")
            print(f"")
            raise
        finally:
            cursor.close()
            conn.close()

    def execute(self, sql, params=None):
        """Execute a non-query statement (e.g., INSERT, UPDATE) and commit, opening and closing connection."""
        conn = self._get_connection()
        logger.info("Executing statement.")
        cursor = conn.cursor()
        try:
            cursor.execute(sql, params or ())
            logger.info("Executed statement.")
            conn.commit()
        except Error as e:
            logger.error("Error Executing statement.")
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    def executemany(self, sql, params_list):
        """Execute a statement multiple times with different parameters and commit, opening and closing connection."""
        conn = self._get_connection()
        logger.info("Executing bulk statement.")
        cursor = conn.cursor()
        try:
            cursor.executemany(sql, params_list)
            logger.info(f"Executed bulk statement with {len(params_list)} records.")
            conn.commit()
        except Error as e:
            logger.error("Error Executing bulk statement.")
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()