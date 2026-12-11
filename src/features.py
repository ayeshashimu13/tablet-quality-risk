"""Reusable helpers for the notebooks."""
import numpy as np
import pandas as pd

MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "maj": 5, "jun": 6,
          "jul": 7, "avg": 8, "sep": 9, "okt": 10, "nov": 11, "dec": 12}


def to_month(text):
    """'nov.18' (Slovenian month abbreviation) -> Timestamp 2018-11-01."""
    name, year = text.split(".")
    return pd.Timestamp(year=2000 + int(year), month=MONTHS[name], day=1)


def first_hours(g, hours=1.0):
    """Keep one batch's readings up to `hours` of production after good tablets start (10-second rows)."""
    g = g.reset_index(drop=True)
    production = (g["tbl_speed"] > 0) & (g["produced"] > 0)
    if not production.any():
        return g
    return g.loc[: production.idxmax() + int(hours * 360)]


def batch_features(g):
    """Summarise one batch's 10-second readings into one row."""
    g = g.reset_index(drop=True)
    running = g["tbl_speed"] > 0
    production = running & (g["produced"] > 0)
    prod = g[production]

    # time between first and last running row
    if running.any():
        first, last = running.idxmax(), running[::-1].idxmax()
        stop_share = 1 - running.loc[first:last].mean()
    else:
        stop_share = np.nan

    run_hours = running.sum() * 10 / 3600
    first_prod = production.idxmax() if production.any() else None
    startup_waste = g.loc[first_prod, "waste"] if first_prod is not None else np.nan

    force_median = prod["main_comp"].median()
    srel = prod.loc[prod["SREL"] <= 15, "SREL"]          # drop start-up spikes, as in the paper

    return pd.Series({
        "run_hours": run_hours,
        "stop_share": stop_share,
        "speed_changes_per_h": (g.loc[running, "tbl_speed"].diff().fillna(0) != 0).sum() / max(run_hours, 0.1),
        "startup_waste": startup_waste,
        "waste_total": g["waste"].max(),
        "force_mean": prod["main_comp"].mean(),
        "force_cv": prod["main_comp"].std() / prod["main_comp"].mean(),
        "force_out_of_range": ((prod["main_comp"] - force_median).abs() > 0.10 * force_median).mean(),
        "fill_mean": prod["tbl_fill"].mean(),
        "fill_sd": prod["tbl_fill"].std(),
        "srel_mean": srel.mean(),
        "srel_p95": srel.quantile(0.95),
        "ejection_mean": prod["ejection"].mean(),
        "ejection_max": prod["ejection"].max(),
        "stiffness_max": prod["stiffness"].max(),
        "cyl_main_mean": prod["cyl_main"].mean(),
        "rows": len(g),
    })
