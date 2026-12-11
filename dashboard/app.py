"""Batch quality early-warning dashboard.

Run from the project folder:
    .venv/bin/streamlit run dashboard/app.py

It reads only files the notebooks saved in outputs/. Run notebooks 01-09 first.
"""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

OUT = Path(__file__).resolve().parent.parent / "outputs"
st.set_page_config(page_title="Batch quality early warning", layout="wide")


@st.cache_data
def load():
    pred = pd.read_csv(OUT / "test_predictions.csv", parse_dates=["month"])
    pred = pred.merge(pd.read_csv(OUT / "batch_drivers.csv"), on="batch", how="left")
    pred = pred.merge(pd.read_csv(OUT / "mspc_scores.csv"), on="batch", how="left")
    return {
        "pred": pred,
        "sources": pd.read_csv(OUT / "source_risk.csv"),
        "adjusted": pd.read_csv(OUT / "source_adjusted.csv").iloc[0],
        "lots": pd.read_csv(OUT / "lot_risk.csv"),
        "shap": pd.read_csv(OUT / "shap_overall.csv", index_col=0)["mean_abs_shap"],
        "moments": pd.read_csv(OUT / "decision_moments.csv"),
        "charts": pd.read_csv(OUT / "control_chart_summary.csv"),
    }


d = load()
pred = d["pred"]

st.title("Batch quality early warning")
st.caption(
    "Public data: Žagar & Mihelič (2022), one tablet product, one site, anonymised; all batches met specification. "
    "Low-release = slowest tablet ≤ 80 % in 30 min (internal alert level). Scores for the newest 211 batches "
    "(Nov 2020 to Apr 2021), never used to build the model. Advisory only, not a release decision."
)

flag = pred[pred["alert"] == 1]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Batches scored", len(pred))
c2.metric("Flagged (rolling top-20 % rule)", len(flag))
c3.metric("Low-release batches caught", f"{flag['low_release'].sum()} of {pred['low_release'].sum()}")
c4.metric("Source 5 vs 3, adjusted odds ratio", f"{d['adjusted']['odds_ratio_source5_vs_3']:.1f}×",
          help=f"95 % CI {d['adjusted']['ci_low']:.2f}–{d['adjusted']['ci_high']:.2f}; adjusted for strength and period, clustered by API lot")

t1, t2, t3, t4 = st.tabs(["Batch risk list", "Why this batch?", "Suppliers and lots", "Process monitoring"])

with t1:
    left, right = st.columns([1, 3])
    strengths = sorted(pred["strength"].unique())
    pick = left.multiselect("Strength", strengths, default=strengths)
    only = left.checkbox("Only flagged batches", value=True)
    v = pred[pred["strength"].isin(pick)]
    v = v[v["alert"] == 1] if only else v
    right.dataframe(
        v.sort_values("risk_prob", ascending=False)[
            ["batch", "month", "strength", "api_code", "api_batch", "risk_prob", "pred_dissolution_min",
             "pred_low_90", "pred_high_90", "driver_1", "dissolution_min"]].rename(columns={
            "api_code": "API source", "api_batch": "API lot", "risk_prob": "chance low-release",
            "pred_dissolution_min": "predicted %", "pred_low_90": "90% low", "pred_high_90": "90% high",
            "driver_1": "main reason", "dissolution_min": "actual % (lab, later)"}),
        hide_index=True, use_container_width=True,
        column_config={"month": st.column_config.DateColumn(format="MMM YYYY"),
                       "chance low-release": st.column_config.ProgressColumn(min_value=0, max_value=0.5, format="percent")})
    st.caption("Alert rule: score in the top 20 % of the previous 50 batches (no future data). "
               "The actual result is shown only to check the model; in use it arrives later from the lab.")

with t2:
    a, b = st.columns(2)
    a.subheader("Top drivers overall (SHAP)")
    top10 = d["shap"].head(10).rename_axis("feature").reset_index()
    a.altair_chart(alt.Chart(top10).mark_bar().encode(
        x=alt.X("mean_abs_shap:Q", title="average push on risk score"),
        y=alt.Y("feature:N", sort="-x", title=None, axis=alt.Axis(labelLimit=320))), use_container_width=True)
    a.subheader("How early can we know?")
    a.dataframe(d["moments"].rename(columns={"test AUC": "AUC", "95% low": "low", "95% high": "high"}),
                hide_index=True, use_container_width=True)
    b.subheader("One batch")
    batch = b.selectbox("Batch", pred.sort_values("risk_prob", ascending=False)["batch"])
    r = pred[pred["batch"] == batch].iloc[0]
    b.write(f"**Chance low-release:** {r['risk_prob']:.0%}  |  **Predicted:** {r['pred_dissolution_min']:.1f} % "
            f"(90 % range {r['pred_low_90']:.1f}–{r['pred_high_90']:.1f})  |  **{r['strength']}**, API source {r['api_code']}")
    b.write("**Main factors raising the risk:**")
    for k in (1, 2, 3):
        b.write(f"{k}. {r[f'driver_{k}']}")
    b.caption("SHAP values on the model's log-odds scale.")

with t3:
    a, b = st.columns(2)
    s = d["sources"].set_index("api_code")
    s.index = "source " + s.index.astype(str)
    a.subheader("Low-release rate by API source")
    a.bar_chart(s["low_rate"])
    a.dataframe(s[["batches", "low", "expected", "obs_vs_exp"]].round(2), use_container_width=True)
    adj = d["adjusted"]
    a.info(f"Source 5 vs source 3, same strength and period: odds ratio {adj['odds_ratio_source5_vs_3']:.2f} "
           f"(95 % CI {adj['ci_low']:.2f}–{adj['ci_high']:.2f}, p = {adj['p']:.3f}), clustered by API lot.")
    b.subheader("API lot watch list (shrunken ratio)")
    lots = d["lots"].sort_values("shrunk_ratio", ascending=False).head(15)
    b.dataframe(lots[["api_lot", "batches", "low", "expected", "shrunk_ratio", "q_value"]].round(3).rename(columns={
        "api_lot": "source-lot", "low": "low-release", "shrunk_ratio": "obs ÷ exp (shrunk)", "q_value": "q (FDR)"}),
        hide_index=True, use_container_width=True)
    b.caption("No single lot is significant after the false-discovery correction: the signal is at supplier level.")

with t4:
    st.subheader("Multivariate control chart (PCA Hotelling T²) and dissolution control charts")
    m = pred[["batch", "T2", "SPE", "out_of_control", "low_release"]].copy()
    m["status"] = m["low_release"].map({1: "low-release", 0: "normal"})
    st.altair_chart(alt.Chart(m).mark_circle(size=40).encode(
        x=alt.X("batch:Q", title="batch (production order)", scale=alt.Scale(zero=False)),
        y=alt.Y("T2:Q", scale=alt.Scale(type="log"), title="Hotelling T² (log)"),
        color=alt.Color("status:N", scale=alt.Scale(domain=["normal", "low-release"], range=["#3a6ea5", "#c0504d"])),
        tooltip=["batch", "T2", "SPE", "status"]), use_container_width=True)
    st.write(f"Out-of-control batches (T² or SPE above the 99 % limit): **{int(m['out_of_control'].sum())} of {len(m)}**. "
             "Low-release batches were not process outliers.")
    st.dataframe(d["charts"].round(2), hide_index=True, use_container_width=True)
    st.caption("Index vs 80 % = (mean − 80) / 3σ, against the internal alert level, not the registered specification. "
               "20 mg: the 8-in-a-row run rule fires in Jan 2021.")
