"""Tennessee Medicare Outpatient Spending — Streamlit dashboard (v1)."""
import pandas as pd
import streamlit as st

st.set_page_config(page_title="TN Medicare Outpatient Spending", layout="wide")

st.title("Tennessee Medicare Outpatient Hospital Spending — 2020")
st.markdown(
    "Interactive dashboard based on the CMS Medicare Outpatient Hospitals "
    "by Provider and Service file (Tennessee, 2020)."
)

q2 = pd.read_csv("outputs/tables/q2.csv")
st.subheader("Top 10 APC codes by estimated Medicare payment")
st.dataframe(q2)
