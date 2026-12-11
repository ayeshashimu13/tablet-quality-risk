# Application kit: Novo Nordisk Data Science Graduate Programme (manufacturing)

All numbers come from the notebooks (final run 11 Dec 2026). Don't round them up.

## CV entry

**Tablet manufacturing quality: prediction, process monitoring and supplier risk** (Python, scikit-learn, statsmodels, SHAP, Streamlit), on public data from 1,005 production batches
- Built press features from 4.7 M sensor readings, and validated risk models with time-ordered selection, lot-level bootstrap, calibration and an alert rule fixed in advance. Showed that the model (AUC 0.68) adds little over a strength-and-supplier rule (0.66).
- Quantified supplier risk: one API source had 2.5× the odds of slow-release batches (95 % CI 1.4–4.6), adjusted for strength and period, with lot-clustered errors.
- Built continued-process-verification charts (PCA Hotelling T², run rules) that would have flagged a dissolution shift months early. Wrote a model card with intended use, a CQA/CMA/CPP map and a monitoring plan.

One-line version:
*Analysed 1,005 real tablet batches: honest risk models, supplier risk (adjusted OR 2.5), and PCA-based process monitoring with a model card.*

## Cover letter paragraph

With a supply chain degree and an MSc in data science, I tested whether factory data can flag slow-release tablet batches before the final lab test.
On 1,005 real batches, a carefully validated model added little over knowing the tablet strength and the API supplier. Treated properly, the supplier effect was real (2.5× the odds).
Standard process-monitoring charts would have caught a drift months early. That mix of honest modelling, process monitoring and supply-side thinking is what I'd like to bring to Novo Nordisk's manufacturing data science work.

## 60-second interview story

- **Problem:** dissolution is only known at the end, from a lab test. Can earlier data give a usable warning, and where should a site act?
- **Data:** public data on 1,005 real batches: raw materials, lot genealogy, 4.7 million press readings, final quality.
- **Method:** I chose models only on older batches and tested once on the newest 211. I added error bars that resample whole lots, checked calibration, and fixed the alert rule in advance.
- **Result:** the model reached AUC 0.68, about the same as a simple strength-and-supplier rule (0.66). So I followed the signal. The supplier effect held up after adjusting for strength and period (odds ratio 2.5). The press stayed in statistical control, but a run rule on the 20 mg chart would have flagged a downward shift in January 2021.
- **So what:** use the score as a planning aid before pressing, put the supplier finding into supplier management, and run CPV charts. Don't build a bigger model.
- **Limits:** one product, all batches in spec, my own 80 % alert line, and population shift, so the model needs shadow mode and recalibration.

## Likely questions

- *Why not a deep learning model on the full time series?* Even with good press features, process data added little over materials. The evidence pointed to the supplier, and a bigger model would only fit noise in 36 test events.
- *What is Hotelling T²?* The distance of a batch from normal operation, inside a PCA model of the normal process. SPE catches batches that break the usual pattern.
- *Why cluster by lot?* Batches from one API lot are related. Treating them as independent makes the uncertainty look smaller than it is.
- *Why a funnel plot and FDR?* With 120 lots, some look bad by chance. The funnel and the false-discovery correction stop us blaming a lot on luck.
- *How would you deploy it at Novo?* Shadow mode first, monthly monitoring of AUC and calibration, changes only under change control, inputs from validated systems (ALCOA+), and QA keeps the decision.
