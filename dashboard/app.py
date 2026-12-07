"""Streamlit dashboard reading the KPI tables from ClickHouse."""
import clickhouse_connect
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="E-commerce Big Data", layout="wide")
st.title("E-commerce events: Big Data dashboard")


@st.cache_resource
def get_client():
    return clickhouse_connect.get_client(
        host="localhost", port=8123, username="admin", password="admin123"
    )


client = get_client()


def load(name):
    return client.query_df(f"SELECT * FROM shop.{name}")


revenue = load("kpi_revenue_category").sort_values("revenue", ascending=False)
daily = load("kpi_daily_events").sort_values("day")
funnel = load("kpi_funnel").sort_values("users", ascending=False)

col1, col2, col3 = st.columns(3)
col1.metric("Total revenue", f"{revenue.revenue.sum():,.0f} $")
col2.metric("Orders", f"{int(revenue.orders.sum()):,}")
col3.metric("Events stored", f"{client.command('SELECT count() FROM shop.events'):,}")

left, right = st.columns(2)
left.plotly_chart(px.bar(revenue, x="category", y="revenue",
                         title="Revenue per category"),
                  use_container_width=True)
right.plotly_chart(px.bar(funnel, x="event_type", y="users",
                          title="Distinct users per event type"),
                   use_container_width=True)

selected = st.multiselect("Event types", sorted(daily.event_type.unique()),
                          default=list(daily.event_type.unique()))
filtered = daily[daily.event_type.isin(selected)]
st.plotly_chart(px.line(filtered, x="day", y="count", color="event_type",
                        title="Events per day"), use_container_width=True)
