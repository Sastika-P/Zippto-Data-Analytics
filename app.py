import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Zippto Analytics",
    page_icon="📊",
    layout="wide"
)

NAVY = "#142477"

st.markdown("""
<style>
.block-container {
    padding: 0.5rem 0.8rem !important;
    max-width: 100% !important;
}
h1 {
    color: #142477 !important;
    text-align: center;
    font-size: 25px !important;
    margin-bottom: 5px;
}
h3 {
    color: #142477 !important;
    font-size: 14px !important;
    text-align: center;
}
[data-testid="stMetric"] {
    background: white;
    padding: 7px 3px;
    border-radius: 6px;
    box-shadow: 1px 2px 5px #cccccc;
    text-align: center;
}
[data-testid="stMetricLabel"] {
    font-size: 11px;
    justify-content: center;
}
[data-testid="stMetricValue"] {
    font-size: 21px;
    justify-content: center;
}
[data-testid="stVerticalBlock"] {
    gap: 0.35rem;
}
</style>
""", unsafe_allow_html=True)

st.title("ZIPPTO – BUSINESS & DATA ANALYTICS")
st.caption("Business Performance | 28 September – 22 November 2026")

# KPI CARDS
kpis = [
    ("Delivered Orders", "316,981"),
    ("Launch Orders", "173,726"),
    ("Night Orders", "29,343"),
    ("Night Share", "16.89%"),
    ("Repeat Customers", "7,687"),
    ("Repeat Rate", "85.72%"),
    ("Day Margin / Order", "₹97.17"),
    ("Night Margin / Order", "₹-21.52")
]

for start in [0, 4]:
    cols = st.columns(4)
    for col, (label, value) in zip(cols, kpis[start:start+4]):
        col.metric(label, value)

# FOUR COMPACT CHARTS
c1, c2, c3, c4 = st.columns(4)

layout = dict(
    height=250,
    margin=dict(l=8, r=8, t=15, b=8),
    paper_bgcolor="white",
    plot_bgcolor="white",
    font=dict(size=10, color="#333333"),
    showlegend=False
)

with c1:
    st.markdown("### Average Order Value")

    df = pd.DataFrame({
        "Period": ["Day", "Night"],
        "AOV (₹)": [575.30, 475.08]
    })

    fig = px.bar(
        df, x="Period", y="AOV (₹)",
        text_auto=".2f"
    )
    fig.update_traces(marker_color=NAVY)
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True,
                    config={"displayModeBar": False})

with c2:
    st.markdown("### Contribution Margin")

    df = pd.DataFrame({
        "Period": ["Day", "Night"],
        "Margin (₹)": [97.17, -21.52]
    })

    fig = px.bar(
        df, x="Period", y="Margin (₹)",
        text_auto=".2f"
    )
    fig.update_traces(marker_color=NAVY)
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True,
                    config={"displayModeBar": False})

with c3:
    st.markdown("### Night Margin by City")

    df = pd.DataFrame({
        "City": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"],
        "Margin (₹)": [-1.77, -9.41, -50.65, -52.14]
    })

    fig = px.bar(
        df, x="Margin (₹)", y="City",
        orientation="h", text_auto=".2f"
    )
    fig.update_traces(marker_color=NAVY)
    fig.update_layout(
        **layout,
        yaxis=dict(autorange="reversed")
    )
    st.plotly_chart(fig, use_container_width=True,
                    config={"displayModeBar": False})

with c4:
    st.markdown("### Free Delivery Experiment")

    df = pd.DataFrame({
        "Group": ["Control", "Free Delivery"],
        "Orders per Customer": [0.6501, 0.7467]
    })

    fig = px.bar(
        df, x="Group", y="Orders per Customer",
        text_auto=".3f"
    )
    fig.update_traces(marker_color=NAVY)
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True,
                    config={"displayModeBar": False})

# COMPACT BUSINESS CONCLUSION
st.markdown("""
<div style="
background:#e8edf7;
padding:9px;
border-left:5px solid #142477;
border-radius:5px;
font-size:13px;
">
<b>KEY BUSINESS INSIGHT:</b>
Night operations generate a negative contribution margin of ₹21.52 per order.
Free delivery increases order frequency by 14.85%, but reduces contribution
margin per assigned customer by ₹19.17. Review night operating costs and
reconsider the free-delivery subsidy.
</div>
""", unsafe_allow_html=True)

st.caption("ZIPPTO | SQL • PYTHON • STREAMLIT")