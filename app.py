import streamlit as st
import pandas as pd
import plotly.express as px
import gspread
from google.auth import default

st.set_page_config(
    page_title="All Markets Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("🌐 ALL MARKETS INTELLIGENCE")
st.caption("Market Research Dashboard")

@st.cache_data(ttl=60)
def load_data():
    creds, _ = default()
    gc = gspread.authorize(creds)

    sh = gc.open("ALL MARKETS INTELLIGENCE 2026")

    result = {}

    for ws in sh.worksheets():
        values = ws.get_all_values()

        if values:
            result[ws.title] = pd.DataFrame(
                values[1:],
                columns=values[0]
            )
        else:
            result[ws.title] = pd.DataFrame()

    return result

try:
    data = load_data()
    st.success("Google Sheets Data Loaded")

    if st.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()

    selected = st.sidebar.selectbox(
        "Select Sheet",
        list(data.keys())
    )

    df = data[selected].copy()

    st.subheader(selected)
    st.metric("Total Records", len(df))

    if not df.empty:
        st.dataframe(df, use_container_width=True)

        if "Price" in df.columns:
            df["Price"] = pd.to_numeric(
                df["Price"], errors="coerce"
            )

            if "Symbol" in df.columns:
                fig = px.bar(
                    df,
                    x="Symbol",
                    y="Price",
                    title="Market Price Overview"
                )
                st.plotly_chart(
                    fig, use_container_width=True
                )

    else:
        st.info("No data available in this sheet.")

except Exception as e:
    st.error(f"Connection Error: {e}")
