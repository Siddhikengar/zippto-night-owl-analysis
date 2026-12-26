import pandas as pd
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl", layout="wide")


@st.cache_data
def load():
    d = pd.read_csv("orders_clean.csv.gz", parse_dates=["date"])
    d["hour_band"] = pd.cut(d["hour"], [-1, 0, 1, 2, 3, 9, 15, 21, 23],
                            labels=["00-01", "01-02", "02-03", "03-04", "06-10", "10-16", "16-22", "22-24"]).astype(str)
    return d


data = load()
st.title("Zippto Night Owl: do late-night orders make money?")

st.sidebar.header("Filters")
st.sidebar.caption("Leave a box empty to include everything.")
period = st.sidebar.radio("Period", ["Since launch (28 Sep)", "All 16 weeks"])
view = data[data["week"] >= 9] if period.startswith("Since") else data
for label, col in [("City", "city"), ("Hour band (IST)", "hour_band"), ("Week", "week"), ("Experiment group", "experiment_group")]:
    picked = st.sidebar.multiselect(label, sorted(view[col].unique()))
    if picked:
        view = view[view[col].isin(picked)]

if view.empty:
    st.warning("No orders match these filters.")
    st.stop()


def summary(d):
    per_customer = d["customer_id"].value_counts()
    return {"Orders": len(d), "GMV (Rs crore)": d["gmv"].sum() / 1e7, "AOV (Rs)": d["gmv"].mean(),
            "Margin per order (Rs)": d["cm"].mean(), "Repeat rate (%)": (per_customer >= 2).mean() * 100,
            "On-time (%)": d["on_time"].mean() * 100}


for box, (name, value) in zip(st.columns(6), summary(view).items()):
    box.metric(name, f"{value:,.0f}" if name == "Orders" else f"{value:,.2f}")
st.caption("Margin is after rider, packaging and night store cost, before refunds. Night orders are promised 15 minutes, day orders 10. "
           "Repeat rate is the share of customers in the current selection with 2 or more orders.")


def table(by):
    rows = {key: summary(group) for key, group in view.groupby(by)}
    return pd.DataFrame.from_dict(rows, orient="index").round(2).rename_axis(by)


st.subheader("By week")
weekly = table("week")
metric = st.selectbox("Metric", list(weekly.columns), index=3)
st.line_chart(weekly[metric])

left, right = st.columns(2)
left.subheader("Margin per order by hour band")
left.bar_chart(view.groupby("hour_band")["cm"].mean())
right.subheader("Margin per order by city")
right.bar_chart(view.groupby("city")["cm"].mean())

st.subheader("Drill down: city, then store, then day, then orders")
st.dataframe(table("city"))
city = st.selectbox("Open a city", sorted(view["city"].unique()))
view = view[view["city"] == city]
st.dataframe(table("store_id"))
store = st.selectbox("Open a store", sorted(view["store_id"].unique()))
view = view[view["store_id"] == store]
day = st.selectbox("Open a day", sorted(view["date"].dt.date.unique()))
st.dataframe(view[view["date"].dt.date == day].drop(columns=["date", "city", "store_id"]), hide_index=True)