import duckdb
from config import settings

def check_data():
    conn = duckdb.connect(str(settings.DB_PATH), read_only=True)
    
    print("--- Gold Product Summary ---")
    df_summary = conn.execute("SELECT * FROM gold_product_summary").df()
    print(df_summary)
    print("\nUnique Products:", df_summary['product_name'].unique())
    
    print("\n--- Gold Sentiment Daily ---")
    df_daily = conn.execute("SELECT product_name, COUNT(*) as rows FROM gold_sentiment_daily GROUP BY 1").df()
    print(df_daily)
    
    print("\n--- Gold Rating Distribution ---")
    df_rating = conn.execute("SELECT product_name, COUNT(*) as rows FROM gold_rating_distribution GROUP BY 1").df()
    print(df_rating)
    
    conn.close()

if __name__ == "__main__":
    check_data()
