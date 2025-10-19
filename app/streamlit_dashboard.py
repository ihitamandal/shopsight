import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px
from product_query import get_data
from summarize_insights import summarize_insights
from forecasts import predict_forecasts

# Streamlit interface
st.title("ShopSight Dashboard")

st.markdown(
    """
    Welcome! You can use this dashboard to search any product you would like, and see the historical trends and insights, as well as predictions for future trends.
    """,
    unsafe_allow_html=True
)

query_text = st.text_input("What item would you like to learn more about?")

# Session state to store last dataframe
if "last_df" not in st.session_state:
    st.session_state.last_df = None
if "last_fig" not in st.session_state:
    st.session_state.last_fig = None
if "summary_text" not in st.session_state:
    st.session_state.summary_text = None

if st.button("Show Results"):
    with st.spinner("Processing your query... This may take a few seconds."):
        try:
            # Execute SQL
            df = get_data(query_text)
            
            if df is None or df.empty:
                st.warning("No results found! Please try a different query")
                st.session_state.last_df = None
                st.session_state.last_fig = None
                st.session_state.summary_text = None
            else:
                # Aggregate sales over time
                st.session_state.summary_text = None
                st.session_state.last_df = None
                if 't_dat' in df.columns and 'price' in df.columns:
                    df['t_dat'] = pd.to_datetime(df['t_dat'])
                    sales_history = df.groupby('t_dat').agg(total_sales=('price', 'sum')).reset_index()
                    
                    # Plot
                    fig = px.line(
                        sales_history,
                        x='t_dat',
                        y='total_sales',
                        title='Historic Sales Over Time',
                        labels={'t_dat': 'Date', 'total_sales': 'Total Sales ($)'}
                    )
                    # st.plotly_chart(fig)
                    st.session_state.last_fig = fig
                    st.session_state.last_df = df
                else:
                    st.dataframe(df)  # Show raw table if no t_dat or price
                    st.session_state.last_df = None
                    st.session_state.last_fig = None
        except Exception as e:
            st.error(f"Error executing SQL: {e}")
            st.session_state.last_df = None
            st.session_state.last_fig = None
            st.session_state.summary_text = None

# -----------------------------
# Display stored visualization (if exists)
if st.session_state.last_fig is not None:
    st.plotly_chart(st.session_state.last_fig)

# -----------------------------
# Summarize insights button
if st.session_state.last_df is not None:
    if st.button("Summarize Insights"):
        with st.spinner("Generating insights summary..."):
            try:
                summary_text = summarize_insights(st.session_state.last_df)
                forecast_text = predict_forecasts(st.session_state.last_df)
                st.session_state.summary_text = summary_text + '\n' + forecast_text
            except Exception as e:
                st.error(f"Error generating summary: {e}")

# -----------------------------
# Display summary text if available
if st.session_state.summary_text:
    st.subheader("📊 Insights Summary")
    st.write(st.session_state.summary_text)
