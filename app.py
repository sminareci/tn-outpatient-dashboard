"""Tennessee Medicare Outpatient Spending — Streamlit dashboard (v2)."""
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="TN Medicare Outpatient Spending", layout="wide")

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw" / "Medicare_OP_Hospitals_by_Provider_and_Service_2020.csv"
Q2 = ROOT / "outputs" / "tables" / "q2.csv"
Q6 = ROOT / "outputs" / "tables" / "q6.csv"

st.title("Tennessee Medicare Outpatient Hospital Spending — 2020")
st.markdown(
    "Interactive dashboard based on the CMS Medicare Outpatient Hospitals "
    "by Provider and Service file (Tennessee, 2020)."
)

# Load data
@st.cache_data
def load_raw():
    return pd.read_csv(RAW)

@st.cache_data
def load_q2():
    return pd.read_csv(Q2)

@st.cache_data
def load_q6():
    return pd.read_csv(Q6)

df = load_raw()
q2 = load_q2()
q6 = load_q6()

# Derived estimated payment per row
df["est_payment"] = df["Avg_Mdcr_Pymt_Amt"] * df["CAPC_Srvcs"]

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")

cities = sorted(df["Rndrng_Prvdr_City"].dropna().unique())
selected_cities = st.sidebar.multiselect("City", cities)

apcs = sorted(df["APC_Cd"].dropna().astype(str).unique())
selected_apcs = st.sidebar.multiselect("APC code", apcs)

hospital_query = st.sidebar.text_input("Hospital name contains")

filtered = df.copy()
if selected_cities:
    filtered = filtered[filtered["Rndrng_Prvdr_City"].isin(selected_cities)]
if selected_apcs:
    filtered = filtered[filtered["APC_Cd"].astype(str).isin(selected_apcs)]
if hospital_query:
    filtered = filtered[
        filtered["Rndrng_Prvdr_Org_Name"].str.contains(hospital_query, case=False, na=False)
    ]

# ---------- KPI row ----------
total_payment = filtered["est_payment"].sum()
total_services = filtered["CAPC_Srvcs"].sum()
n_hospitals = filtered["Rndrng_Prvdr_CCN"].nunique()
n_apcs = filtered["APC_Cd"].nunique()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Estimated Medicare payment", f"${total_payment:,.0f}")
col2.metric("Total services", f"{total_services:,.0f}")
col3.metric("Hospitals", f"{n_hospitals:,}")
col4.metric("APC codes", f"{n_apcs:,}")

st.markdown(f"*Showing {len(filtered):,} of {len(df):,} provider-APC rows after filters.*")
st.divider()

# ---------- Chart 1: top 10 APC codes (from the filtered data) ----------
st.subheader("Top 10 APC codes by estimated Medicare payment")
top_apc = (
    filtered.groupby(["APC_Cd", "APC_Desc"], as_index=False)["est_payment"]
    .sum()
    .sort_values("est_payment", ascending=False)
    .head(10)
)
top_apc["APC label"] = top_apc["APC_Cd"].astype(str) + " — " + top_apc["APC_Desc"]
st.bar_chart(top_apc.set_index("APC label")["est_payment"])

# ---------- Chart 2: payment-to-charge ratio by hospital ----------
st.subheader("Medicare-allowed per dollar of submitted charges, by hospital")
charge = (
    filtered.dropna(subset=["Avg_Tot_Sbmtd_Chrgs", "Avg_Mdcr_Alowd_Amt"])
    .groupby("Rndrng_Prvdr_Org_Name", as_index=False)
    .agg(avg_charge=("Avg_Tot_Sbmtd_Chrgs", "mean"),
         avg_allowed=("Avg_Mdcr_Alowd_Amt", "mean"))
)
charge["allowed_per_charge"] = charge["avg_allowed"] / charge["avg_charge"]
charge = charge.sort_values("allowed_per_charge", ascending=False).head(15)
st.bar_chart(charge.set_index("Rndrng_Prvdr_Org_Name")["allowed_per_charge"])

# ---------- Chart 3: urban/rural comparison (q6, unfiltered — statewide reference) ----------
st.subheader(
    "Payment per service by area type (metropolitan vs. micropolitan vs. rural) — statewide reference"
)
st.bar_chart(q6.set_index("area_type")["avg_payment_per_service"])
st.caption("Statewide comparison; not affected by the filters above.")

# ---------- Data table ----------
st.subheader("Filtered data")
st.dataframe(filtered)

st.caption(
    "Source: CMS Medicare Outpatient Hospitals — by Provider and Service (Tennessee, 2020). "
    "Estimated payment = Avg_Mdcr_Pymt_Amt × CAPC_Srvcs. Descriptive analysis; not causal."
)