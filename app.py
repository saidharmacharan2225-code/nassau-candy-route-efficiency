import streamlit as st, pandas as pd, plotly.express as px, plotly.graph_objects as go
from analysis import load, route_table, state_table, mode_table, FACTORY_COORDS

st.set_page_config(page_title="Nassau Candy – Route Efficiency", page_icon="🍬", layout="wide")
@st.cache_data
def get(): return load("nassau.csv")
df = get()

st.title("🍬 Factory-to-Customer Shipping Route Efficiency")
st.caption("Nassau Candy Distributor · lead time = Ship Date − Order Date")

with st.sidebar:
    st.header("Filters")
    d0, d1 = df["Order Date"].min().date(), df["Order Date"].max().date()
    rng = st.date_input("Order date range", (d0, d1), min_value=d0, max_value=d1)
    regions = st.multiselect("Region", sorted(df["Region"].unique()), default=sorted(df["Region"].unique()))
    states = st.multiselect("State / Province (optional)", sorted(df["State/Province"].unique()))
    modes = st.multiselect("Ship mode", sorted(df["Ship Mode"].unique()), default=sorted(df["Ship Mode"].unique()))
    lo, hi = int(df["Lead Time"].min()), int(df["Lead Time"].max())
    thr = st.slider("Delay threshold (days)", lo, hi, int(df["Lead Time"].quantile(.75)))
    min_orders = st.slider("Min orders per route", 5, 100, 30)

f = df[df["Region"].isin(regions) & df["Ship Mode"].isin(modes)]
if states: f = f[f["State/Province"].isin(states)]
if len(rng)==2: f = f[(f["Order Date"].dt.date>=rng[0])&(f["Order Date"].dt.date<=rng[1])]
if f.empty: st.warning("No data for these filters."); st.stop()

rt = route_table(f, "Route", thr, min_orders); stt = state_table(f, thr, 10)
c = st.columns(5)
c[0].metric("Orders", f"{len(f):,}"); c[1].metric("Avg lead time (d)", f"{f['Lead Time'].mean():.0f}")
c[2].metric("Routes analysed", len(rt)); c[3].metric("Delay frequency", f"{(f['Lead Time']>thr).mean()*100:.1f}%")
c[4].metric("Lead-time std (d)", f"{f['Lead Time'].std():.0f}")
st.info("Note: ship dates in the supplied dataset sit ~2.5–4.5 years after order dates, so absolute day counts are not physically realistic. "
        "Use them as a **relative** measure for ranking and comparing routes.")

t1,t2,t3,t4 = st.tabs(["Route Efficiency","Geographic Map","Ship Mode Comparison","Route Drill-Down"])
with t1:
    if rt.empty: st.warning("No routes meet the minimum-order filter.")
    else:
        a,b = st.columns(2)
        a.subheader("Top 10 most efficient"); a.dataframe(rt.head(10).round(1), use_container_width=True)
        b.subheader("Bottom 10 least efficient"); b.dataframe(rt.tail(10).iloc[::-1].round(1), use_container_width=True)
        top = pd.concat([rt.head(10), rt.tail(10)])
        st.plotly_chart(px.bar(top, x="AvgLead", y="Route", color="EfficiencyScore", orientation="h",
            color_continuous_scale="RdYlGn", title="Average lead time – fastest vs slowest routes").update_yaxes(autorange="reversed"), use_container_width=True)
        st.subheader("Route performance leaderboard"); st.dataframe(rt.round(1), use_container_width=True)
with t2:
    US = {"Alabama":"AL","Arizona":"AZ","Arkansas":"AR","California":"CA","Colorado":"CO","Connecticut":"CT","Delaware":"DE","Florida":"FL","Georgia":"GA","Idaho":"ID","Illinois":"IL","Indiana":"IN","Iowa":"IA","Kansas":"KS","Kentucky":"KY","Louisiana":"LA","Maine":"ME","Maryland":"MD","Massachusetts":"MA","Michigan":"MI","Minnesota":"MN","Mississippi":"MS","Missouri":"MO","Montana":"MT","Nebraska":"NE","Nevada":"NV","New Hampshire":"NH","New Jersey":"NJ","New Mexico":"NM","New York":"NY","North Carolina":"NC","North Dakota":"ND","Ohio":"OH","Oklahoma":"OK","Oregon":"OR","Pennsylvania":"PA","Rhode Island":"RI","South Carolina":"SC","South Dakota":"SD","Tennessee":"TN","Texas":"TX","Utah":"UT","Vermont":"VT","Virginia":"VA","Washington":"WA","West Virginia":"WV","Wisconsin":"WI","Wyoming":"WY","District of Columbia":"DC"}
    m = stt.copy(); m["code"] = m["State/Province"].map(US); m = m.dropna(subset=["code"])
    fig = px.choropleth(m, locations="code", locationmode="USA-states", color="AvgLead", scope="usa",
        color_continuous_scale="RdYlGn_r", hover_data=["Orders","DelayFreq"], title="US heatmap – average lead time by state (red = slower)")
    for n,(la,lo_) in FACTORY_COORDS.items():
        fig.add_trace(go.Scattergeo(lat=[la], lon=[lo_], mode="markers+text", text=[n], textposition="top center", marker=dict(size=9,color="black",symbol="star"), name=n, showlegend=False))
    st.plotly_chart(fig, use_container_width=True)
    st.subheader("Regional bottlenecks")
    bt = stt[(stt["AvgLead"]>stt["AvgLead"].median())&(stt["Orders"]>stt["Orders"].median())].sort_values("AvgLead", ascending=False)
    st.caption("High volume AND above-median lead time = congestion-prone states"); st.dataframe(bt.round(1), use_container_width=True)
    st.plotly_chart(px.scatter(stt, x="Orders", y="AvgLead", size="Sales", hover_name="State/Province", color="DelayFreq", color_continuous_scale="RdYlGn_r"), use_container_width=True)
with t3:
    mt = mode_table(f); st.dataframe(mt.round(2), use_container_width=True)
    st.plotly_chart(px.box(f, x="Ship Mode", y="Lead Time", color="Ship Mode", title="Lead-time distribution by ship mode"), use_container_width=True)
    st.plotly_chart(px.bar(mt, x="Ship Mode", y="Margin%", title="Gross margin by ship mode (cost–time trade-off, descriptive)"), use_container_width=True)
with t4:
    s = st.selectbox("State / Province", sorted(f["State/Province"].unique()))
    sd = f[f["State/Province"]==s]
    st.write(f"**{s}** — {len(sd):,} orders, avg lead {sd['Lead Time'].mean():.0f} d")
    st.dataframe(route_table(sd,"Factory",thr,1).round(1), use_container_width=True)
    mon = sd.set_index("Order Date")["Lead Time"].resample("MS").mean().reset_index()
    st.plotly_chart(px.line(mon, x="Order Date", y="Lead Time", markers=True, title=f"Monthly avg lead time – {s}"), use_container_width=True)
    st.subheader("Order-level shipment timelines")
    st.dataframe(sd[["Order ID","Order Date","Ship Date","Ship Mode","Factory","City","Lead Time"]].sort_values("Lead Time", ascending=False).head(200), use_container_width=True)
