# Model card and process map

Written in the spirit of a GxP model lifecycle (intended use, data, performance, limits, monitoring, change control).
This is a portfolio study on public data. **It is not a validated system.**

## 1. Intended use

| | |
|---|---|
| **Purpose** | Planning aid: rank upcoming batches by their chance of a low-release dissolution result (slowest tablet ≤ 80 % in 30 min), so extra sampling or lab priority can go where it matters most |
| **Decision point** | Before pressing (materials and lots known). Scoring after the first hour or after pressing adds little (notebook 09) |
| **Users** | Production planning, QA, procurement (supplier view) |
| **Not for** | Batch release, replacing the dissolution test, or real-time release testing (RTRT). Release stays with the registered lab method |
| **Human in the loop** | Every alert is advisory. QA decides whether to act |

## 2. Data

- Žagar & Mihelič (2022), Scientific Data 9:99. 1,005 batches of one film-coated tablet, one site, Nov 2018 to Apr 2021. Anonymised. CC BY 4.0.
- Inputs: raw-material certificates and incoming tests (API, lactose, SMCC, starch), lot genealogy, press time series (10 s), in-process tablet checks.
- Target: `dissolution_min` ≤ 80 %, an internal alert level chosen for this study (10.3 % of batches). All batches met the registered specification.
- Known data issues: hidden missing values (space-only cells) in API results, all from API source 3. Integer dissolution results, with 54 of the 104 low-release batches at exactly 80 %.

## 3. Process map: what the features mean in QbD terms

| QbD term | Meaning | Variables in this project |
|---|---|---|
| **CQA**, critical quality attribute | Product property that must stay in limits for the patient | Dissolution (slowest tablet, average); also impurities, residual solvent (not modelled) |
| **CMA**, critical material attribute | Property of an input material that can affect a CQA | API particle size (d10/d50/d90), water, impurities; SMCC tap and bulk density, particle size, water; lactose sieve fractions, water; starch pH, water; **API source and lot** |
| **CPP**, critical process parameter | Process setting or behaviour that can affect a CQA | Main compression force (level, variability, time off target), fill depth, tablet height (cylinder), SREL, ejection force, punch stiffness, speed changes, stops, start-up waste |
| **IPC**, in-process control | Checks during manufacture | Tablet core tensile strength, weight RSD, press yield |

## 4. Performance (newest 211 batches, Nov 2020 to Apr 2021, used once)

| Metric | Value |
|---|---|
| ROC AUC, after pressing | 0.68 (95 % lot-bootstrap 0.54–0.79) |
| ROC AUC, before pressing | 0.65 (0.54–0.76) |
| Rule-based reference (strength + API source) | 0.66, so the model adds little over it |
| Alert with a cut-off fixed on training data | 37 flagged, 13 of 36 low-release caught; hit rate 35 % vs 17 % base rate |
| Calibration | mean predicted 11 % vs 17 % observed (under-predicts after the shift in 20 mg) |
| Regression of dissolution value | MAE 3.1 points, equal to the strength + source average; 90 % range covered 86 % |

## 5. Known limitations

- One product, one site, anonymised IDs. No external validation.
- The 80 % line is not the registered specification. Results are sensitive to it (AUC 0.74 at ≤ 78 %, 0.56 at ≤ 82 %).
- Population shift: the test period has no 5 mg batches, and 20 mg dissolution moved down (the CPV run rule fires in Jan 2021).
- Correlated features. SHAP and supplier findings are associations, not causes.
- Lot-history features assume lab results arrive about 15 batches (about two weeks) after manufacture.

## 6. Monitoring and change control (what would be needed before any real use)

1. **Shadow mode:** score batches for 3 to 6 months without acting, and compare with lab results.
2. **Performance monitoring:** monthly AUC, calibration (observed vs predicted rate) and alert hit rate, with agreed action limits.
3. **Input monitoring:** the PCA T²/SPE charts (notebook 08) on the inputs. Out-of-pattern batches are scored with caution.
4. **Recalibration and retraining** only under change control: a documented trigger, a re-validation on a held-out recent period, and QA approval.
5. **Data integrity (ALCOA+):** inputs read from the validated source systems (LIMS, MES, historian), with an audit trail of model versions and scores.
6. Any move towards use in release decisions would need a formal validation package and regulatory engagement. It is out of scope here.
