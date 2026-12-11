# Slow-release risk in tablet manufacturing: prediction, process monitoring and supplier risk

Can factory data flag a tablet batch at risk of slow dissolution **before** the final lab test, and where should a site act?
This project answers that on **1,005 real production batches**. The evaluation is built to survive a validation review:
time-ordered model selection, lot-level bootstrap error bars, calibration, an alert rule fixed in advance, and label sensitivity.
It adds the tools a manufacturing site actually uses: **multivariate SPC for continued process verification**, a **decision and cost analysis**,
**supplier statistics adjusted for confounders**, and a **model card**.

## Key findings

1. **The predictable risk sits in the materials, not the press.** On the newest 211 batches the model reaches ROC AUC **0.68** (95 % range 0.54–0.79).
   That is barely above a simple rule using **tablet strength + API supplier** (0.66). Scoring **before pressing** gives 0.65, so waiting for process data adds little.
   Predicting the dissolution value itself doesn't beat the strength-and-supplier average either (MAE 3.1 points for both).
2. **API supplier is a real risk factor.** Source 5 vs source 3, same strength and period, standard errors clustered by lot:
   **odds ratio 2.53 (95 % CI 1.41–4.55, p = 0.002)**. No single lot survives a false-discovery correction, so the signal is at **supplier level**.
3. **The press stayed in control. 20 mg dissolution drifted.** A PCA (Hotelling T², SPE) model flags 2 of 211 batches, about what chance gives, and none of them low-release.
   A standard run rule on the 20 mg dissolution chart would have flagged a downward shift in **January 2021**.
4. **An alert only pays off in a narrow band.** With a cut-off fixed on training data, the alert flags 37 batches and catches 13 of 36 low-release ones (35 % hit rate vs 17 %).
   It is the cheapest policy only if a missed batch costs about **3–7.5×** an extra check.

**Recommendation:** use the score as a **planning aid before pressing**, next to supplier scorecards and CPV control charts. Don't use it as a release tool.
The bigger lever is the supplier (and the process mean), not a bigger model.

![Supplier funnel](outputs/figures/api_lot_funnel.png)

## Why this matters for an oral solid-dose manufacturer

Dissolution is the critical quality attribute that links a tablet to how much drug reaches the patient. For oral products, including peptide tablets such as oral semaglutide,
early warning on release and supplier-driven variation is part of continued process verification and of the move towards real-time release testing.

## Data

[Žagar & Mihelič (2022), Scientific Data 9:99](https://doi.org/10.1038/s41597-022-01203-x). Data: [figshare 10.6084/m9.figshare.c.5645578.v1](https://doi.org/10.6084/m9.figshare.c.5645578.v1) (CC BY 4.0).
1,005 batches of one film-coated tablet (4 strengths), one site, Nov 2018 to Apr 2021. It covers raw-material results, lot genealogy, 4,720,208 tablet-press readings (every 10 s),
in-process checks and final quality. **All batches met specification.** "Low-release" = slowest tablet ≤ 80 % in 30 min, an internal alert level (10.3 % of batches).

## Notebooks

| # | Content |
|---|---|
| [01](notebooks/01_data_overview.ipynb) | Data inventory, timeline, dissolution by strength |
| [02](notebooks/02_clean_lab_data.ipynb) | Hidden missing values; missingness traced to one API source (not at random) |
| [03](notebooks/03_press_features.ipynb) | 4.7 M press readings → 17 batch features; checked against the authors' features (r = 0.98–1.00) |
| [04](notebooks/04_target_and_stages.ipynb) | Target, lot-history features (lagged to avoid leakage), decision points, time split (train 794 / test 211 newest) |
| [05](notebooks/05_models.ipynb) | Classification: time-ordered CV, two rule-based baselines, lot bootstrap, within-strength AUC, Platt calibration, alert rules fixed in advance, label sensitivity, grouped-vs-random leakage check |
| [05b](notebooks/05b_predict_dissolution.ipynb) | Regression of dissolution with 90 % split-conformal ranges |
| [06](notebooks/06_explain_with_shap.ipynb) | SHAP drivers |
| [07](notebooks/07_supply_chain_view.ipynb) | Supplier and lot risk: adjusted logistic model with lot-clustered errors, funnel plot, empirical-Bayes shrinkage, FDR |
| [08](notebooks/08_process_monitoring.ipynb) | CPV: PCA-based MSPC (T², SPE), contribution plot, dissolution control charts with run rules, capability-style index |
| [09](notebooks/09_decision_point_and_cost.ipynb) | Before pressing vs first hour vs after pressing; cost comparison of alert policies |
| [dashboard](dashboard/app.py) | Streamlit: risk list with prediction ranges, drivers, supplier and lot view, process monitoring |
| [model card](docs/model_card.md) | Intended use, CQA/CMA/CPP map, performance, limits, monitoring and change control |

## Results at a glance (test set: 211 newest batches, 36 low-release)

| | Result |
|---|---|
| Classifier AUC, after pressing | 0.68 (0.54–0.79) |
| Rule: strength / strength + supplier | 0.61 / 0.66 |
| AUC before pressing / after the first hour | 0.65 / 0.66 |
| AUC within a single strength | 0.62–0.82 |
| Alert fixed in advance | 37 flagged, 13 of 36 caught (95 % range 18–57 %) |
| Rolling alert (top 20 % of the previous 50 scores; used in the dashboard) | 49 flagged, 15 of 36 caught |
| Calibration | mean predicted 11 % vs 17 % observed (population shift) |
| Label line ≤ 78 / 80 / 82 % | AUC 0.74 / 0.68 / 0.56: better at clearly slow batches |
| Regression MAE (model vs strength + supplier mean) | 3.1 vs 3.1 points; 90 % range covered 86 % |
| Shuffled / grouped-by-lot / time-ordered CV | 0.78 / 0.76 / 0.72: the optimism comes mainly from time drift |
| Supplier odds ratio (5 vs 3, adjusted, lot-clustered) | 2.53 (1.41–4.55) |
| MSPC out-of-control batches | 2 of 211 |

![Catch curve](outputs/figures/catch_curve.png)
![MSPC](outputs/figures/mspc_charts.png)
![Dissolution control charts](outputs/figures/control_charts_dissolution.png)

## Limitations

- One product, one site, anonymised IDs; no external validation.
- The 80 % line is an internal alert level, not the registered specification, and results depend on it (see the label sensitivity).
- The test period has no 5 mg batches and a lower 20 mg mean, so probabilities need recalibration in use.
- SHAP and supplier results are associations from observational data. "Source 5" can't be identified.
- Lot-history features assume final results arrive about 15 batches (about two weeks) later. Cost figures are in relative units with explicit assumptions.

## Reproduce

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python get_data.py                       # downloads ~30 MB, checks MD5, unzips
jupyter notebook notebooks/              # run 01 → 09 in order (05 before 05b)
streamlit run dashboard/app.py
```
Shared helpers are in `src/features.py`.
