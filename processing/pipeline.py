import json
from datetime import datetime
from db_manager import DBManager
from processing.cleaning import clean_text
from processing.nlp import analyze_sentiment, extract_keywords
from quality.validator import validate_review
from utils.logger import logger

class ProcessingPipeline:
    def __init__(self, db_manager: DBManager):
        self.db = db_manager

    def run(self):
        """Runs the Bronze -> Silver transformation."""
        conn = self.db.get_connection()
        
        # Fetch unprocessed records from Bronze
        # In a real system, we'd track processed IDs. For now, we'll just process everything 
        # and use ON CONFLICT DO UPDATE/IGNORE in Silver.
        logger.info("Fetching raw data from Bronze layer...")
        raw_records = conn.execute("SELECT ingest_id, source, raw_data FROM bronze_reviews").fetchall()
        
        if not raw_records:
            logger.info("No records to process in Bronze layer.")
            return

        logger.info(f"Processing {len(raw_records)} records...")
        
        processed_data = []
        
        for record in raw_records:
            ingest_id, source_name, raw_json = record
            try:
                data = json.loads(raw_json)
                
                # Validate data
                validated_record = validate_review(data)
                if not validated_record:
                    continue

                # Extract fields from validated record
                review_id = validated_record.id
                product = validated_record.product
                date_str = validated_record.date
                rating = validated_record.rating
                original_text = validated_record.text
                source_name = validated_record.source # Use source from record or keep from ingestion metadata? 
                # In our mock, source is in the record. In real life, might be separate.
                # Let's use the one from the record for consistency with the contract.
                
                # Transform
                cleaned_text = clean_text(original_text)
                sentiment = analyze_sentiment(cleaned_text)
                keywords = extract_keywords(cleaned_text)
                
                # Prepare for Silver
                # Schema: review_id, product_name, review_date, rating, review_text, source, processed_timestamp
                # We need to add sentiment columns to Silver or Gold. 
                # Let's add them to Silver for simplicity in this prototype, 
                # or we can store them in a separate analysis table.
                # For this prototype, let's alter the Silver table to include sentiment.
                
                processed_data.append((
                    review_id,
                    product,
                    date_str,
                    rating,
                    cleaned_text,
                    source_name,
                    sentiment["polarity"],
                    sentiment["subjectivity"]
                ))
                
            except Exception as e:
                logger.error(f"Error processing record {ingest_id}: {e}")
        
        # Update Silver Table Schema if needed (Hack for prototype: Add columns if not exist)
        try:
            conn.execute("ALTER TABLE silver_reviews ADD COLUMN IF NOT EXISTS sentiment_score DOUBLE")
            conn.execute("ALTER TABLE silver_reviews ADD COLUMN IF NOT EXISTS subjectivity_score DOUBLE")
        except:
            pass

        # Bulk Insert into Silver
        logger.info("Inserting into Silver layer...")
        conn.executemany("""
            INSERT INTO silver_reviews (
                review_id, product_name, review_date, rating, review_text, source, 
                sentiment_score, subjectivity_score
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT (review_id) DO UPDATE SET
                sentiment_score = EXCLUDED.sentiment_score,
                subjectivity_score = EXCLUDED.subjectivity_score
        """, processed_data)
        
        logger.info("Processing complete.")

if __name__ == "__main__":
    db = DBManager()
    pipeline = ProcessingPipeline(db)
    pipeline.run()
    db.close_connection()
