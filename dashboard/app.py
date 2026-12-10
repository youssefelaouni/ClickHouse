"""Step 5: dashboard that shows the KPI tables.

Run:  streamlit run dashboard/app.py   (opens http://localhost:8501)
"""
import clickhouse_connect
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="E-commerce Big Data", layout="wide")
st.title("E-commerce events: Big Data dashboard")

client = clickhouse_connect.get_client(host="localhost", port=8123,
                                       username="admin", password="admin123")

# Read the KPI tables made by sql_jobs/kpis.py
revenue = client.query_df("SELECT * FROM shop.kpi_revenue_category ORDER BY revenue DESC")
funnel = client.query_df("SELECT * FROM shop.kpi_funnel ORDER BY users DESC")
daily = client.query_df("SELECT * FROM shop.kpi_daily_events ORDER BY day")
total_events = client.command("SELECT count() FROM shop.events")

# Row 1: three numbers
col1, col2, col3 = st.columns(3)
col1.metric("Total revenue", f"{revenue['revenue'].sum():,.0f} $")
col2.metric("Orders", f"{int(revenue['orders'].sum()):,}")
col3.metric("Events stored", f"{total_events:,}")

# Row 2: two bar charts
col1, col2 = st.columns(2)
col1.plotly_chart(px.bar(revenue, x="category", y="revenue", title="Revenue per category"), use_container_width=True)
col2.plotly_chart(px.bar(funnel, x="event_type", y="users", title="Distinct users per event type"), use_container_width=True)

# Row 3: events per day, the user picks which event types to show
types = st.multiselect("Event types", ["view", "cart", "purchase"],
                       default=["view", "cart", "purchase"])
chosen = daily[daily["event_type"].isin(types)]
st.plotly_chart(px.line(chosen, x="day", y="count", color="event_type", title="Events per day"), use_container_width=True)
