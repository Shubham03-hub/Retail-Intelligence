import sys, sqlite3; from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import pandas as pd, plotly.express as px, streamlit as st
from src.analytics import queries, DB
from src.llm_assistant import ask

st.set_page_config(page_title="Retail Intelligence", page_icon="🛍️", layout="wide")
if not DB.exists() or not (ROOT / "reports/rfm_customers.csv").exists():
    with st.spinner("Building the data for the first time..."):
        from src import generate, pipeline, analytics
        generate.main(); pipeline.run(); analytics.run()

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;800&display=swap');
html, body, [class*="st-"]:not([data-testid="stIconMaterial"]) {font-family:'Figtree',sans-serif}
.hero {background:#102A43;color:#fff;padding:26px 30px;border-radius:14px;border-bottom:6px solid #F2B134;margin-bottom:18px}
.hero h1 {color:#fff;margin:0;padding:0;font-size:2.1rem}.hero p {margin:6px 0 0;color:#cfe3ea}
[data-testid="stMetric"] {background:#fff;border:1px solid #dbe4ea;border-radius:12px;padding:14px;
 transition:transform .15s cubic-bezier(.16,1,.3,1),border-color .15s}
[data-testid="stMetric"]:hover {transform:translateY(-3px);border-color:#0F766E}
@media (prefers-reduced-motion:reduce) {[data-testid="stMetric"] {transition:none;transform:none!important}}
</style><div class="hero"><h1>Retail Intelligence</h1>
<p>Sales, products, customers and stock. Synthetic demonstration data in INR.</p></div>""", unsafe_allow_html=True)

COLORS = ["#0F766E", "#102A43", "#F2B134", "#3B82A0", "#C2495B"]
px.defaults.color_discrete_sequence = COLORS
def show(fig, title):
    fig.update_layout(title=title, height=360, margin=dict(l=10, r=10, t=50, b=10), colorway=COLORS,
                      paper_bgcolor="#fff", plot_bgcolor="#fff", transition_duration=300)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

def load():
    with sqlite3.connect(DB) as con:
        return pd.read_sql("SELECT f.*, p.category FROM fact_sales f JOIN dim_product p USING(sku)", con, parse_dates=["order_date"])

base = load()
st.sidebar.header("Filters")
years = st.sidebar.multiselect("Year", sorted(base.order_date.dt.year.unique()), placeholder="All years")
regions = st.sidebar.multiselect("Region", sorted(base.region.unique()), placeholder="All regions")
cats = st.sidebar.multiselect("Category", sorted(base.category.unique()), placeholder="All categories")

@st.fragment(run_every="10s")
def live():
    d = load()
    if years: d = d[d.order_date.dt.year.isin(years)]
    if regions: d = d[d.region.isin(regions)]
    if cats: d = d[d.category.isin(cats)]
    if d.empty: return st.info("No sales match these filters. Remove one to see results.")
    s = d[d.is_return == 0]; net = d.net_sales.sum(); orders = s.order_id.nunique()
    k = st.columns(3) + st.columns(3)
    k[0].metric("Net sales", f"₹{net/1e7:.2f} Cr")
    k[1].metric("Orders", f"{orders:,}")
    k[2].metric("Average order", f"₹{s.net_sales.sum()/max(orders,1):,.0f}")
    k[3].metric("Margin", f"{d.margin.sum()/net:.1%}" if net else "n/a")
    k[4].metric("Return rate", f"{-d[d.is_return==1].quantity.sum()/max(s.quantity.sum(),1):.1%}")
    k[5].metric("Known customers", f"{s[s.customer_id!='UNKNOWN'].customer_id.nunique():,}")
    t1, t2, t3, t4 = st.tabs(["Sales", "Products", "Customers", "Stock"])
    with t1:
        m = d.groupby(d.order_date.dt.strftime("%Y-%m"))[["net_sales", "margin"]].sum().reset_index()
        show(px.area(m, x="order_date", y=["net_sales", "margin"], markers=True).update_layout(yaxis_title="INR", xaxis_title="", legend_title="", hovermode="x unified").update_traces(stackgroup=None, fill="tozeroy"), "Monthly sales and margin")
        a, b = st.columns(2)
        with a: show(px.bar(d.groupby("region", as_index=False).net_sales.sum().sort_values("net_sales"), x="net_sales", y="region", orientation="h"), "Sales by region")
        with b: show(px.pie(d.groupby("category", as_index=False).net_sales.sum(), names="category", values="net_sales", hole=.6, color_discrete_sequence=COLORS), "Category share")
    with t2:
        p = d.groupby(["sku", "category"], as_index=False)[["net_sales", "margin", "quantity"]].sum()
        p["margin_pct"] = 100 * p.margin / p.net_sales
        a, b = st.columns(2)
        with a: show(px.bar(p.nlargest(10, "net_sales").sort_values("net_sales"), x="net_sales", y="sku", color="category", orientation="h", color_discrete_sequence=COLORS), "Top 10 products")
        with b: show(px.scatter(p, x="net_sales", y="margin_pct", color="category", size=p.quantity.clip(lower=1), hover_name="sku", log_x=True, color_discrete_sequence=COLORS), "Sales against margin %")
        st.dataframe(p.sort_values("net_sales", ascending=False), hide_index=True, width="stretch")
        st.download_button("Download product table", p.to_csv(index=False), "products.csv", on_click="ignore")
    with t3:
        st.caption("Segments and product pairs use all data and ignore the filters.")
        rfm = pd.read_csv(ROOT / "reports/rfm_customers.csv"); rfm["segment"] = "Group " + rfm.segment.astype(str)
        a, b = st.columns(2)
        with a: show(px.scatter(rfm, x="recency", y="monetary", color="segment", log_y=True, color_discrete_sequence=COLORS, hover_data=["frequency"]), "Customer segments: days since purchase and spend")
        with b:
            st.subheader("Average by segment")
            st.dataframe(rfm.groupby("segment")[["recency", "frequency", "monetary"]].mean().round(1), width="stretch")
            st.subheader("Bought together")
            st.dataframe(pd.read_csv(ROOT / "reports/basket_pairs.csv").head(8), hide_index=True, width="stretch")
    with t4:
        st.caption("Stock snapshot with 90-day demand, across all regions and years.")
        with sqlite3.connect(DB) as con: inv = pd.read_sql(queries()["inventory_risk"], con)
        if cats: inv = inv[inv.category.isin(cats)]
        c = st.columns(3)
        for col, name in zip(c, ["stockout risk", "overstock", "ok"]): col.markdown(f"### {(inv.status==name).sum()}\n{name.capitalize()} products")
        st.dataframe(inv[inv.status != "ok"], hide_index=True, width="stretch",
                     column_config={"days_cover": st.column_config.ProgressColumn("Days of cover", min_value=0, max_value=200, format="%.0f")})
live()

st.subheader("Ask a question")
question = st.text_input("Try: sales by region, monthly trend, stock risk")
if question:
    sql, res = ask(question)
    if sql is None: st.warning("Ask about sales, region, category, trend, repeat customers or stock.")
    else:
        st.dataframe(res, hide_index=True)
        with st.expander("Show the SQL"): st.code(sql, language="sql")
