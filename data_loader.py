from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Tuple

import pandas as pd

WEEK_LABELS_METRICS = [f"L{i}W_ROLL" for i in range(8, -1, -1)]
WEEK_LABELS_ORDERS = [f"L{i}W" for i in range(8, -1, -1)]

COUNTRY_MAP = {
    "AR": "Argentina",
    "BR": "Brazil",
    "CL": "Chile",
    "CO": "Colombia",
    "CR": "Costa Rica",
    "EC": "Ecuador",
    "MX": "Mexico",
    "PE": "Peru",
    "UY": "Uruguay",
}

COUNTRY_ALIASES = {
    "argentina": "AR",
    "brazil": "BR",
    "brasil": "BR",
    "chile": "CL",
    "colombia": "CO",
    "costa rica": "CR",
    "ecuador": "EC",
    "mexico": "MX",
    "méxico": "MX",
    "peru": "PE",
    "perú": "PE",
    "uruguay": "UY",
}


@lru_cache(maxsize=2)
def load_data(xlsx_path: str | Path) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    xlsx_path = Path(xlsx_path)

    metrics_wide = pd.read_excel(xlsx_path, sheet_name="RAW_INPUT_METRICS")
    orders_wide = pd.read_excel(xlsx_path, sheet_name="RAW_ORDERS")

    metrics_long = metrics_wide.melt(
        id_vars=["COUNTRY", "CITY", "ZONE", "ZONE_TYPE", "ZONE_PRIORITIZATION", "METRIC"],
        value_vars=WEEK_LABELS_METRICS,
        var_name="WEEK",
        value_name="VALUE",
    )
    metrics_long["WEEK_NUM"] = metrics_long["WEEK"].str.extract(r"L(\d+)W").astype(int)
    metrics_long["IS_CURRENT_WEEK"] = metrics_long["WEEK_NUM"].eq(0)
    metrics_long["COUNTRY_NAME"] = metrics_long["COUNTRY"].map(COUNTRY_MAP)

    orders_long = orders_wide.melt(
        id_vars=["COUNTRY", "CITY", "ZONE", "METRIC"],
        value_vars=WEEK_LABELS_ORDERS,
        var_name="WEEK",
        value_name="VALUE",
    )
    orders_long["WEEK_NUM"] = orders_long["WEEK"].str.extract(r"L(\d+)W").astype(int)
    orders_long["IS_CURRENT_WEEK"] = orders_long["WEEK_NUM"].eq(0)
    orders_long["COUNTRY_NAME"] = orders_long["COUNTRY"].map(COUNTRY_MAP)

    return metrics_long, orders_long, metrics_wide
