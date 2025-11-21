import json
from typing import List
from ingestion.base import DataSource
from db_manager import DBManager
from utils.logger import logger

class IngestionPipeline:
    def __init__(self, db_manager: DBManager):
        self.db = db_manager

    def run(self, sources: List[DataSource]):
        """Runs the ingestion process for multiple sources."""
        conn = self.db.get_connection()
        
        total_ingested = 0
        
        for source in sources:
            logger.info(f"Starting ingestion from {source.source_name}...")
            try:
                reviews = source.fetch_reviews()
                if not reviews:
                    logger.warning(f"No reviews found for {source.source_name}.")
                    continue
                
                # Bulk insert into Bronze layer
                # We insert the raw JSON blob to preserve the original structure
                logger.info(f"Inserting {len(reviews)} records into Bronze layer...")
                
                # Prepare data for insertion
                # Schema: ingest_id (auto), source, ingest_timestamp (auto), raw_data (json)
                insert_data = []
                for r in reviews:
                    insert_data.append((source.source_name, json.dumps(r)))
                
                conn.executemany(
                    "INSERT INTO bronze_reviews (source, raw_data) VALUES (?, ?)",
                    insert_data
                )
                
                total_ingested += len(reviews)
                logger.info(f"Successfully ingested {len(reviews)} records from {source.source_name}.")
                
            except Exception as e:
                logger.error(f"Error ingesting from {source.source_name}: {e}")
                # In a real system, we might raise or continue depending on policy
                
        logger.info(f"Ingestion complete. Total records: {total_ingested}")

if __name__ == "__main__":
    # Test run
    from ingestion.trustpilot_source import TrustpilotSource
    
    db = DBManager()
    db.init_schema() # Ensure schema exists
    
    pipeline = IngestionPipeline(db)
    # Scrape 3 pages for testing
    pipeline.run([TrustpilotSource(max_pages=3)])
    db.close_connection()
