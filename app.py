import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="TrafficIQ | Website Analytics", page_icon="🌐", layout="wide", initial_sidebar_state="expanded")
DATA_PATH = Path(__file__).parent / "data" / "traffic.csv"

@st.cache_data
def load_sample():
    return pd.read_csv(DATA_PATH, parse_dates=["Date"])

def prepare(df):
    required = ["Date", "Source", "Medium", "Campaign", "Device", "Landing Page", "Visits", "Conversions", "Bounce Rate"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))
    d = df[required].copy()
    d["Date"] = pd.to_datetime(d["Date"], errors="coerce")
    for c in ["Visits", "Conversions", "Bounce Rate"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d = d.dropna(subset=["Date", "Visits", "Conversions", "Bounce Rate"])
    d = d[(d["Visits"] >= 0) & (d["Conversions"] >= 0) & (d["Bounce Rate"].between(0,100))]
    d["Conversion Rate"] = (d["Conversions"] / d["Visits"].replace(0, pd.NA) * 100).fillna(0)
    d["Month"] = d["Date"].dt.to_period("M").astype(str)
    d["Week"] = d["Date"].dt.to_period("W").astype(str)
    return d

def pct(v):
    return f"{v:.1f}%"

if "traffic" not in st.session_state:
    st.session_state.traffic = prepare(load_sample())

data = st.session_state.traffic.copy()
st.sidebar.markdown("# 🌐 TrafficIQ")
st.sidebar.caption("Website Traffic & Acquisition Analytics")
page = st.sidebar.radio("Navigation", ["Executive Overview", "Acquisition Analysis", "Audience & Pages", "Data Management"])
st.sidebar.divider()
st.sidebar.metric("Records loaded", f"{len(data):,}")
if st.sidebar.button("Restore sample dataset", use_container_width=True):
    st.session_state.traffic = prepare(load_sample())
    st.rerun()

st.title("TrafficIQ")
st.caption("Understand where visitors come from, what they engage with and which channels convert.")

if page == "Executive Overview":
    with st.container(border=True):
        a,b,c = st.columns(3)
        start, end = data.Date.min().date(), data.Date.max().date()
        date_from = a.date_input("Start date", start)
        date_to = b.date_input("End date", end)
        sources = c.multiselect("Traffic sources", sorted(data.Source.unique()), default=sorted(data.Source.unique()))
    if date_from > date_to:
        st.error("Start date must be on or before end date.")
        st.stop()
    f = data[(data.Date.dt.date >= date_from) & (data.Date.dt.date <= date_to) & data.Source.isin(sources)]
    visits = int(f.Visits.sum())
    conversions = int(f.Conversions.sum())
    conv_rate = conversions / visits * 100 if visits else 0
    avg_bounce = (f["Bounce Rate"] * f.Visits).sum() / visits if visits else 0
    sessions = len(f)
    k1,k2,k3,k4 = st.columns(4)
    k1.metric("Total visits", f"{visits:,}")
    k2.metric("Conversions", f"{conversions:,}")
    k3.metric("Conversion rate", pct(conv_rate))
    k4.metric("Weighted bounce rate", pct(avg_bounce))
    st.markdown("### Traffic performance")
    left,right = st.columns([1.35,1])
    with left:
        trend = f.groupby("Date", as_index=False).agg(Visits=("Visits","sum"), Conversions=("Conversions","sum")).sort_values("Date")
        fig = px.area(trend, x="Date", y="Visits", title="Daily website visits", markers=False)
        fig.update_traces(line_color="#4F46E5", fillcolor="rgba(79,70,229,0.14)")
        fig.update_layout(height=350, margin=dict(l=10,r=10,t=55,b=10), hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        by_source = f.groupby("Source", as_index=False)["Visits"].sum().sort_values("Visits", ascending=False)
        fig = px.pie(by_source, names="Source", values="Visits", hole=.58, title="Visits by source")
        fig.update_layout(height=350, margin=dict(l=10,r=10,t=55,b=10), legend_title="")
        st.plotly_chart(fig, use_container_width=True)
    left,right = st.columns(2)
    with left:
        source_perf = f.groupby("Source", as_index=False).agg(Visits=("Visits","sum"), Conversions=("Conversions","sum"))
        source_perf["Conversion Rate"] = source_perf["Conversions"] / source_perf["Visits"].replace(0, pd.NA) * 100
        fig = px.bar(source_perf, x="Source", y="Visits", color="Conversion Rate", title="Source reach and conversion rate", color_continuous_scale="Teal")
        fig.update_layout(height=330, margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig, use_container_width=True)
    with right:
        device = f.groupby("Device", as_index=False)["Visits"].sum()
        fig = px.pie(device, names="Device", values="Visits", hole=.58, title="Visits by device")
        fig.update_layout(height=330, margin=dict(l=10,r=10,t=55,b=10), legend_title="")
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("### Channel scorecard")
    score = f.groupby("Source", as_index=False).agg(Visits=("Visits","sum"), Conversions=("Conversions","sum"))
    score["Conversion Rate"] = score["Conversions"] / score["Visits"].replace(0, pd.NA) * 100
    score["Share of Visits"] = score["Visits"] / visits * 100 if visits else 0
    st.dataframe(score.style.format({"Visits":"{:,.0f}","Conversions":"{:,.0f}","Conversion Rate":"{:.2f}%","Share of Visits":"{:.1f}%"}), hide_index=True, use_container_width=True)

elif page == "Acquisition Analysis":
    st.markdown("### Acquisition channel analysis")
    c1,c2 = st.columns(2)
    source_filter = c1.multiselect("Sources", sorted(data.Source.unique()), default=sorted(data.Source.unique()))
    medium_filter = c2.multiselect("Mediums", sorted(data.Medium.unique()), default=sorted(data.Medium.unique()))
    f = data[data.Source.isin(source_filter) & data.Medium.isin(medium_filter)]
    channel = f.groupby(["Source","Medium"], as_index=False).agg(Visits=("Visits","sum"), Conversions=("Conversions","sum"))
    channel["Conversion Rate"] = channel["Conversions"] / channel["Visits"].replace(0, pd.NA) * 100
    fig = px.bar(channel, x="Source", y="Visits", color="Medium", barmode="group", title="Visits by source and medium")
    fig.update_layout(height=390, margin=dict(l=10,r=10,t=55,b=10))
    st.plotly_chart(fig, use_container_width=True)
    fig = px.scatter(channel, x="Visits", y="Conversion Rate", size="Conversions", color="Source", hover_name="Medium",
                     title="Channel efficiency: reach vs conversion rate", size_max=45)
    fig.update_layout(height=390, margin=dict(l=10,r=10,t=55,b=10))
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("#### Campaign performance")
    campaign = f.groupby(["Campaign","Source"], as_index=False).agg(Visits=("Visits","sum"), Conversions=("Conversions","sum"))
    campaign["Conversion Rate"] = campaign["Conversions"] / campaign["Visits"].replace(0, pd.NA) * 100
    campaign = campaign.sort_values("Visits", ascending=False)
    st.dataframe(campaign.style.format({"Visits":"{:,.0f}","Conversions":"{:,.0f}","Conversion Rate":"{:.2f}%"}), hide_index=True, use_container_width=True)
    st.download_button("⬇️ Download acquisition report", campaign.to_csv(index=False).encode("utf-8"), "acquisition_report.csv", "text/csv")

elif page == "Audience & Pages":
    st.markdown("### Audience behaviour")
    left,right = st.columns(2)
    with left:
        device = data.groupby("Device", as_index=False).agg(Visits=("Visits","sum"), Conversions=("Conversions","sum"))
        fig = px.bar(device, x="Device", y=["Visits","Conversions"], barmode="group", title="Engagement by device")
        fig.update_layout(height=350, margin=dict(l=10,r=10,t=55,b=10), legend_title="")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        pages = data.groupby("Landing Page", as_index=False).agg(Visits=("Visits","sum"), Bounce=("Bounce Rate","mean"))
        fig = px.bar(pages.sort_values("Visits", ascending=False), x="Landing Page", y="Visits", color="Bounce", title="Landing page visits and bounce rate", color_continuous_scale="Teal")
        fig.update_layout(height=350, margin=dict(l=10,r=10,t=55,b=10), xaxis_tickangle=-25)
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("#### Landing page scorecard")
    page_score = data.groupby("Landing Page", as_index=False).agg(Visits=("Visits","sum"), Conversions=("Conversions","sum"), Avg_Bounce_Rate=("Bounce Rate","mean"))
    page_score["Conversion Rate"] = page_score["Conversions"] / page_score["Visits"].replace(0, pd.NA) * 100
    st.dataframe(page_score.style.format({"Visits":"{:,.0f}","Conversions":"{:,.0f}","Avg_Bounce_Rate":"{:.1f}%","Conversion Rate":"{:.2f}%"}), hide_index=True, use_container_width=True)
    st.markdown("#### Device and source mix")
    mix = data.groupby(["Source","Device"], as_index=False)["Visits"].sum()
    fig = px.density_heatmap(mix, x="Source", y="Device", z="Visits", histfunc="sum", title="Visits heatmap by source and device", color_continuous_scale="Teal")
    fig.update_layout(height=340, margin=dict(l=10,r=10,t=55,b=10))
    st.plotly_chart(fig, use_container_width=True)

else:
    st.markdown("### Manage website analytics data")
    st.write("Upload your own CSV to replace the current sample data for this session.")
    st.code("Date, Source, Medium, Campaign, Device, Landing Page, Visits, Conversions, Bounce Rate", language="text")
    uploaded = st.file_uploader("Upload traffic CSV", type=["csv"])
    if uploaded is not None:
        try:
            new_data = prepare(pd.read_csv(uploaded))
            if new_data.empty:
                st.error("The file contains no valid rows.")
            else:
                st.session_state.traffic = new_data
                st.success(f"Loaded {len(new_data)} records successfully.")
                st.rerun()
        except Exception as e:
            st.error(f"Unable to load CSV: {e}")
    st.markdown("#### Dataset preview")
    st.dataframe(data.head(25), hide_index=True, use_container_width=True)
    st.download_button("⬇️ Download current dataset", data.drop(columns=["Month","Week","Conversion Rate"], errors="ignore").to_csv(index=False).encode("utf-8"), "website_traffic.csv", "text/csv")
    st.info("Uploaded data is available during this Streamlit session. Download it to keep a copy.")

st.sidebar.divider()
st.sidebar.caption("TrafficIQ · Python · Pandas · Plotly · Streamlit")
