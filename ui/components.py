import streamlit as st
import pandas as pd
import plotly.express as px

def render_header():
    """Renders the dashboard header."""
    st.title("Dyson Customer Feedback Analysis")
    st.markdown("### 🔍 Data Analyst Insights")
    st.markdown("---")

def render_insight_card(title: str, value: str, delta: str = None, context: str = None):
    """Renders a metric card with context (The 'What')."""
    st.metric(label=title, value=value, delta=delta)
    if context:
        st.caption(f"💡 {context}")

def render_action_card(issue: str, recommendation: str, priority: str = "High"):
    """Renders an actionable recommendation (The 'Actions')."""
    color = "red" if priority == "High" else "orange"
    st.markdown(f"""
    <div style="padding: 10px; border-left: 5px solid {color}; background-color: #f0f2f6;">
        <strong>🚨 Issue:</strong> {issue}<br>
        <strong>✅ Recommendation:</strong> {recommendation}
    </div>
    <br>
    """, unsafe_allow_html=True)

def render_sentiment_trend(df: pd.DataFrame, product_name: str = "All Products"):
    """Renders a line chart for sentiment over time (The 'When')."""
    if df.empty:
        st.info("No data for sentiment trend.")
        return
    
    # df comes from gold_sentiment_daily: review_date, product_name, avg_sentiment, review_count
    # We need to aggregate by date if multiple products are selected (or just to be safe)
    daily_sentiment = df.groupby('review_date')['avg_sentiment'].mean().reset_index()
    
    title = f'📉 Sentiment Timeline ({product_name})'
    fig = px.line(daily_sentiment, x='review_date', y='avg_sentiment', title=title)
    fig.update_layout(xaxis_title="Date", yaxis_title="Average Sentiment")
    st.plotly_chart(fig, width="stretch")

def render_rating_distribution(df: pd.DataFrame, product_name: str = "All Products"):
    """Renders a bar chart for rating distribution (The 'Why')."""
    if df.empty:
        st.info("No data for rating distribution.")
        return
        
    # df comes from gold_rating_distribution: product_name, rating, count
    # Aggregate counts by rating
    rating_counts = df.groupby('rating')['count'].sum().reset_index()
    
    title = f'📊 Rating Distribution ({product_name})'
    fig = px.bar(rating_counts, x='rating', y='count', title=title)
    fig.update_layout(xaxis_title="Rating (Stars)", yaxis_title="Count")
    st.plotly_chart(fig, width="stretch")
