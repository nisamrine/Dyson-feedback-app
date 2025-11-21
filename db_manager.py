import duckdb
from config import settings
from utils.logger import logger

class DBManager:
    def __init__(self):
        self.db_path = str(settings.DB_PATH)
        self.conn = None

    def get_connection(self):
        """Establishes and returns a DuckDB connection."""
        if self.conn is None:
            try:
                self.conn = duckdb.connect(self.db_path)
                logger.info(f"Connected to DuckDB at {self.db_path}")
            except Exception as e:
                logger.error(f"Failed to connect to DuckDB: {e}")
                raise
        return self.conn

    def close_connection(self):
        """Closes the DuckDB connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
            logger.info("DuckDB connection closed.")

    def init_schema(self):
        """Initializes the database schema (Bronze, Silver, Gold layers)."""
        conn = self.get_connection()
        
        try:
            # Bronze Layer: Raw ingestion
            conn.execute("""
                CREATE SEQUENCE IF NOT EXISTS seq_review_id;
                CREATE TABLE IF NOT EXISTS bronze_reviews (
                    ingest_id INTEGER DEFAULT nextval('seq_review_id'),
                    source VARCHAR,
                    ingest_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    raw_data JSON
                );
            """)
            
            # Silver Layer: Cleaned and structured
            conn.execute("""
                CREATE TABLE IF NOT EXISTS silver_reviews (
                    review_id VARCHAR PRIMARY KEY,
                    product_name VARCHAR,
                    review_date DATE,
                    rating INTEGER,
                    review_text VARCHAR,
                    source VARCHAR,
                    processed_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            
            # Gold Layer: Analytics (Views or Materialized Tables)
            
            # 1. Daily Sentiment Trend
            conn.execute("""
                CREATE OR REPLACE VIEW gold_sentiment_daily AS
                SELECT 
                    review_date,
                    product_name,
                    AVG(sentiment_score) as avg_sentiment,
                    COUNT(*) as review_count
                FROM silver_reviews
                GROUP BY 1, 2;
            """)

            # 2. Product Performance Summary
            conn.execute("""
                CREATE OR REPLACE VIEW gold_product_summary AS
                SELECT
                    product_name,
                    COUNT(*) as total_reviews,
                    AVG(rating) as avg_rating,
                    AVG(sentiment_score) as avg_sentiment,
                    AVG(subjectivity_score) as avg_subjectivity
                FROM silver_reviews
                GROUP BY 1;
            """)
            
            # 3. Negative Feedback Analysis (Low rating + Negative sentiment)
            conn.execute("""
                CREATE OR REPLACE VIEW gold_negative_insights AS
                SELECT
                    review_id,
                    product_name,
                    review_date,
                    review_text,
                    sentiment_score
                FROM silver_reviews
                WHERE rating <= 2 OR sentiment_score < -0.1
                ORDER BY review_date DESC;
            """)

            # 4. Rating Distribution
            conn.execute("""
                CREATE OR REPLACE VIEW gold_rating_distribution AS
                SELECT
                    product_name,
                    rating,
                    COUNT(*) as count
                FROM silver_reviews
                GROUP BY 1, 2;
            """)

            logger.info("Database schema initialized successfully.")
            
        except Exception as e:
            logger.error(f"Schema initialization failed: {e}")
            raise

if __name__ == "__main__":
    db = DBManager()
    db.init_schema()
    db.close_connection()
