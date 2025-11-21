import streamlit as st
import pandas as pd
import duckdb
from config import settings
from ui.components import render_header, render_insight_card, render_action_card, render_sentiment_trend, render_rating_distribution

# Page Config
st.set_page_config(page_title="Dyson Analytics", layout="wide")

# Connect to DuckDB
def get_connection():
    return duckdb.connect(str(settings.DB_PATH), read_only=True)

def load_gold_data(conn):
    """Loads data from Gold views."""
    product_summary = conn.execute("SELECT * FROM gold_product_summary").df()
    sentiment_daily = conn.execute("SELECT * FROM gold_sentiment_daily").df()
    negative_insights = conn.execute("SELECT * FROM gold_negative_insights LIMIT 50").df()
    rating_dist = conn.execute("SELECT * FROM gold_rating_distribution").df()
    return product_summary, sentiment_daily, negative_insights, rating_dist

def main():
    render_header()
    
    conn = get_connection()
    try:
        product_summary, sentiment_daily, negative_insights, rating_dist = load_gold_data(conn)
    except Exception as e:
        st.error(f"Error loading data: {e}. Please run the pipeline first.")
        return
    finally:
        conn.close()

    if product_summary.empty:
        st.info("No data found. Please run the ingestion pipeline.")
        return

    # Sidebar Filters
    st.sidebar.header("Filters")
    products = ["All"] + sorted(list(product_summary['product_name'].unique()))
    selected_product = st.sidebar.selectbox("Select Product", products)

    # Debug Info
    with st.sidebar.expander("🐞 Debug Info"):
        st.write(f"**Selected:** {selected_product}")
        st.write(f"**Total Rows:** {len(product_summary)}")
        
    # Filter Logic
    if selected_product != "All":
        product_summary = product_summary[product_summary['product_name'] == selected_product]
        sentiment_daily = sentiment_daily[sentiment_daily['product_name'] == selected_product]
        negative_insights = negative_insights[negative_insights['product_name'] == selected_product]
        rating_dist = rating_dist[rating_dist['product_name'] == selected_product]
        
    with st.sidebar.expander("🐞 Debug Info (Filtered)"):
        st.write(f"**Filtered Rows:** {len(product_summary)}")

    # --- 1. WHAT: High-Level KPIs ---
    st.subheader("1. WHAT is happening?")
    col1, col2, col3 = st.columns(3)
    
    total_reviews = product_summary['total_reviews'].sum()
    avg_sentiment = product_summary['avg_sentiment'].mean()
    avg_rating = product_summary['avg_rating'].mean()
    
    with col1:
        render_insight_card("Total Reviews", f"{total_reviews}", context="Volume of feedback analyzed")
    with col2:
        render_insight_card("Avg Sentiment", f"{avg_sentiment:.2f}", context="-1 (Negative) to +1 (Positive)")
    with col3:
        render_insight_card("Avg Rating", f"{avg_rating:.1f} / 5.0", context="Customer satisfaction score")

    st.markdown("---")

    # --- 2. WHEN: Timeline Analysis ---
    st.subheader("2. WHEN did it happen?")
    render_sentiment_trend(sentiment_daily, selected_product)
    
    st.markdown("---")

    # --- 3. WHY: Root Cause Analysis ---
    st.subheader("3. WHY are customers unhappy?")
    col_why_1, col_why_2 = st.columns(2)
    
    with col_why_1:
        render_rating_distribution(rating_dist, selected_product)
        
    with col_why_2:
        st.markdown("#### 💬 Recent Negative Feedback")
        if not negative_insights.empty:
            for _, row in negative_insights.head(3).iterrows():
                st.warning(f"**{row['review_date']}**: {row['review_text'][:200]}...")
        else:
            st.success("No recent negative feedback found!")

    st.markdown("---")

    # --- 4. ACTIONS: Recommendations ---
    st.subheader("4. ACTIONS to take")
    
    # Automated Logic for Recommendations
    if avg_sentiment < 0.1:
        render_action_card(
            "Sentiment is critically low.", 
            "Investigate recent negative reviews for product defects or shipping delays.", 
            "High"
        )
    elif avg_rating < 3.5:
        render_action_card(
            "Rating is below benchmark (3.5).", 
            "Analyze 'Why' section to identify common complaints (e.g., battery life, price).", 
            "Medium"
        )
    else:
        st.success("✅ Performance is stable. Continue monitoring for new trends.")

if __name__ == "__main__":
    main()
