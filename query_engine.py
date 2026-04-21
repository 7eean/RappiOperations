from __future__ import annotations

from dataclasses import dataclass
import re
from typing import List, Optional

import pandas as pd


@dataclass
class QueryResult:
    answer: str
    table: Optional[pd.DataFrame] = None
    chart_spec: Optional[dict] = None
    suggestions: Optional[List[str]] = None


SUPPORTED_METRICS = [
    "Gross Profit UE",
    "Lead Penetration",
    "Perfect Orders",
    "Pro Adoption",
    "MLTV Top Verticals Adoption",
    "Restaurants Markdowns / GMV",
    "Restaurants SS > ATC CVR",
    "Restaurants SST > SS CVR",
    "Retail SST > SS CVR",
    "Turbo Adoption",
    "% PRO Users Who Breakeven",
    "% Restaurants Sessions With Optimal Assortment",
    "Non-Pro PTC > OP",
    "Orders",
]


def _normalize(text: str) -> str:
    return text.strip().lower()


def _find_metric(text: str) -> Optional[str]:
    text_low = _normalize(text)

    aliases = {
        "lead penetration": "Lead Penetration",
        "perfect order": "Perfect Orders",
        "perfect orders": "Perfect Orders",
        "gross profit": "Gross Profit UE",
        "gross profit ue": "Gross Profit UE",
        "pro adoption": "Pro Adoption",
        "mltv": "MLTV Top Verticals Adoption",
        "markdowns": "Restaurants Markdowns / GMV",
        "orders": "Orders",
    }

    for alias, metric in aliases.items():
        if alias in text_low:
            return metric

    for metric in SUPPORTED_METRICS:
        if metric.lower() in text_low:
            return metric

    return None


def _find_country(text: str, metrics_df: pd.DataFrame) -> Optional[str]:
    text_low = _normalize(text)

    country_aliases = {
        "mexico": "MX",
        "méxico": "MX",
        "argentina": "AR",
        "brasil": "BR",
        "brazil": "BR",
        "chile": "CL",
        "colombia": "CO",
        "costa rica": "CR",
        "ecuador": "EC",
        "peru": "PE",
        "perú": "PE",
        "uruguay": "UY",
    }

    for alias, code in country_aliases.items():
        if alias in text_low:
            return code

    tokens = re.findall(r"\b[a-z]{2}\b", text_low)

    countries = metrics_df["COUNTRY"].dropna().astype(str).unique().tolist()
    countries_lower_map = {str(c).lower(): str(c) for c in countries}

    for token in tokens:
        if token in countries_lower_map:
            return countries_lower_map[token]

    return None


def _find_zone(text: str, metrics_df: pd.DataFrame) -> Optional[str]:
    text_low = _normalize(text)
    zones = metrics_df["ZONE"].dropna().astype(str).unique().tolist()

    for zone in zones:
        if zone.lower() in text_low:
            return zone

    return None


def _help_result() -> QueryResult:
    return QueryResult(
        answer=(
            "Puedo ayudarte con rankings, comparaciones entre segmentos o países, "
            "tendencias temporales, promedios, cruces entre métricas y preguntas exploratorias "
            "sobre el contenido del dataset."
        ),
        suggestions=[
            "Top 5 zonas con mayor Lead Penetration esta semana",
            "Compara Perfect Orders entre Wealthy y Non Wealthy en México",
            "Promedio de Lead Penetration por país",
            "Qué zonas tienen alto Lead Penetration pero bajo Perfect Orders",
            "Qué países tiene este excel",
        ],
    )


def _result_not_understood() -> QueryResult:
    return QueryResult(
        answer=(
            "No terminé de entender esa consulta. Puedo responder rankings, comparaciones, "
            "tendencias, promedios, cruces entre métricas y preguntas básicas sobre el dataset."
        ),
        suggestions=[
            "Top 5 zonas con mayor Lead Penetration esta semana",
            "Compara Perfect Orders entre Wealthy y Non Wealthy en México",
            "Promedio de Lead Penetration por país",
            "Qué zonas tienen alto Lead Penetration pero bajo Perfect Orders",
            "Qué países tiene este excel",
        ],
    )


def _dataset_countries_query(prompt: str, metrics_df: pd.DataFrame) -> Optional[QueryResult]:
    text = _normalize(prompt)
    triggers = [
        "qué países",
        "que paises",
        "qué pais",
        "que pais",
        "countries",
        "paises tiene este excel",
        "países tiene este excel",
        "países tiene este dataset",
        "paises tiene este dataset",
    ]
    if not any(t in text for t in triggers):
        return None

    countries = sorted(metrics_df["COUNTRY"].dropna().astype(str).unique().tolist())
    table = pd.DataFrame({"COUNTRY": countries})

    answer = (
        f"El dataset incluye información de {len(countries)} países: "
        + ", ".join(countries) + "."
    )

    return QueryResult(
        answer=answer,
        table=table,
        suggestions=[
            "Promedio de Lead Penetration por país",
            "Compara Perfect Orders entre Wealthy y Non Wealthy en México",
        ],
    )


def _dataset_metrics_query(prompt: str, metrics_df: pd.DataFrame) -> Optional[QueryResult]:
    text = _normalize(prompt)
    triggers = [
        "qué métricas",
        "que metricas",
        "qué metricas",
        "metricas tiene",
        "métricas tiene",
        "what metrics",
    ]
    if not any(t in text for t in triggers):
        return None

    metrics = sorted(metrics_df["METRIC"].dropna().astype(str).unique().tolist())
    table = pd.DataFrame({"METRIC": metrics})

    answer = (
        f"El dataset operativo contiene {len(metrics)} métricas distintas. "
        "Te dejo el listado para que veas qué análisis podemos hacer."
    )

    return QueryResult(
        answer=answer,
        table=table,
        suggestions=[
            "Promedio de Lead Penetration por país",
            "Top 5 zonas con mayor Perfect Orders",
        ],
    )


def _top_n_query(prompt: str, metrics_df: pd.DataFrame, orders_df: pd.DataFrame) -> Optional[QueryResult]:
    text = _normalize(prompt)
    if "top" not in text and "mayor" not in text and "mejor" not in text:
        return None

    metric = _find_metric(prompt)
    if not metric:
        return None

    match = re.search(r"top\s+(\d+)", text)
    top_n = int(match.group(1)) if match else 5

    df = orders_df.copy() if metric == "Orders" else metrics_df.copy()
    df = df[df["WEEK_NUM"] == 0]

    if metric != "Orders":
        df = df[df["METRIC"] == metric]

    country = _find_country(prompt, metrics_df)
    if country:
        df = df[df["COUNTRY"] == country]

    table = (
        df.groupby(["COUNTRY", "CITY", "ZONE"], as_index=False)["VALUE"]
        .mean()
        .sort_values("VALUE", ascending=False)
        .head(top_n)
    )

    if table.empty:
        return QueryResult(
            answer=f"No encontré resultados para {metric} con ese filtro.",
            suggestions=["Probá sin filtrar por país", "Probá otra métrica como Perfect Orders o Gross Profit UE"],
        )

    best = table.iloc[0]
    scope_text = f"en {country}" if country else "en todo el dataset"

    answer = (
        f"Estas son las {len(table)} zonas con mejor desempeño en {metric} {scope_text} "
        f"para la semana actual. La zona líder es {best['ZONE']} ({best['CITY']}, {best['COUNTRY']})."
    )

    return QueryResult(
        answer=answer,
        table=table.rename(columns={"VALUE": metric}),
        suggestions=[
            f"Mostrá la evolución de {metric} en {best['ZONE']}",
            f"Compará {metric} entre Wealthy y Non Wealthy",
        ],
    )


def _comparison_zone_type_query(prompt: str, metrics_df: pd.DataFrame) -> Optional[QueryResult]:
    text = _normalize(prompt)

    if "wealthy" not in text or "non wealthy" not in text:
        return None

    metric = _find_metric(prompt)
    if not metric:
        return None

    df = metrics_df[(metrics_df["METRIC"] == metric) & (metrics_df["WEEK_NUM"] == 0)].copy()

    country = _find_country(prompt, metrics_df)
    if country:
        df = df[df["COUNTRY"] == country]

    comp = df.groupby("ZONE_TYPE", as_index=False)["VALUE"].mean().sort_values("VALUE", ascending=False)

    if comp.empty or comp["ZONE_TYPE"].nunique() < 2:
        return QueryResult(
            answer="No encontré suficiente información para comparar esos segmentos.",
            suggestions=["Probá la comparación sin país", "Probá con Perfect Orders o Lead Penetration"],
        )

    best = comp.iloc[0]
    worst = comp.iloc[-1]
    gap = best["VALUE"] - worst["VALUE"]

    country_text = f"en {country}" if country else "en el dataset"
    answer = (
        f"En la semana actual, el segmento {best['ZONE_TYPE']} muestra mejor desempeño en {metric} {country_text}, "
        f"con una brecha de {gap:.2f} puntos frente a {worst['ZONE_TYPE']}."
    )

    return QueryResult(
        answer=answer,
        table=comp.rename(columns={"VALUE": metric}),
        suggestions=[
            f"Compará {metric} por prioridad estratégica",
            f"Mostrá la evolución semanal de {metric}",
        ],
    )


def _average_by_country_query(prompt: str, metrics_df: pd.DataFrame, orders_df: pd.DataFrame) -> Optional[QueryResult]:
    text = _normalize(prompt)

    if "promedio" not in text and "average" not in text:
        return None

    if "país" not in text and "pais" not in text and "country" not in text:
        return None

    metric = _find_metric(prompt)
    if not metric:
        return None

    df = orders_df.copy() if metric == "Orders" else metrics_df.copy()
    df = df[df["WEEK_NUM"] == 0].copy()

    if metric != "Orders":
        df = df[df["METRIC"] == metric]

    table = (
        df.groupby("COUNTRY", as_index=False)["VALUE"]
        .mean()
        .sort_values("VALUE", ascending=False)
        .rename(columns={"VALUE": metric})
    )

    if table.empty:
        return None

    best = table.iloc[0]
    answer = (
        f"Calculé el promedio actual de {metric} por país. "
        f"El país con mejor valor promedio es {best['COUNTRY']}."
    )

    return QueryResult(
        answer=answer,
        table=table,
        suggestions=[
            f"Mostrá el top 5 de zonas en {metric}",
            f"Compará {metric} entre Wealthy y Non Wealthy en México",
        ],
    )


def _trend_query(prompt: str, metrics_df: pd.DataFrame, orders_df: pd.DataFrame) -> Optional[QueryResult]:
    text = _normalize(prompt)

    trend_words = ["evolución", "evolucion", "tendencia", "últimas", "ultimas", "semanas"]
    if not any(w in text for w in trend_words):
        return None

    metric = _find_metric(prompt)
    if not metric:
        return None

    df = orders_df.copy() if metric == "Orders" else metrics_df.copy()
    if metric != "Orders":
        df = df[df["METRIC"] == metric]

    zone = _find_zone(prompt, metrics_df)
    country = _find_country(prompt, metrics_df)

    if zone:
        df = df[df["ZONE"] == zone]
    if country:
        df = df[df["COUNTRY"] == country]

    if not zone and not country:
        return QueryResult(
            answer="Para mostrar una evolución temporal necesito al menos una zona o un país como referencia.",
            suggestions=[
                f"Evolución de {metric} en Chapinero últimas 8 semanas",
                f"Evolución de {metric} en México últimas 8 semanas",
            ],
        )

    table = (
        df.groupby("WEEK_NUM", as_index=False)["VALUE"]
        .mean()
        .sort_values("WEEK_NUM", ascending=False)
        .rename(columns={"VALUE": metric})
    )

    if table.empty:
        return QueryResult(
            answer="No encontré datos suficientes para esa evolución temporal.",
            suggestions=[
                "Probá con otra zona",
                "Probá con otra métrica como Perfect Orders o Lead Penetration",
            ],
        )

    subject = zone if zone else country
    latest = table.iloc[0][metric]
    oldest = table.iloc[-1][metric]

    if oldest != 0:
        delta_pct = ((latest - oldest) / abs(oldest)) * 100
        summary = f"La variación entre el punto más antiguo y el actual es de {delta_pct:.1f}%."
    else:
        summary = "No pude calcular una variación porcentual robusta porque la base inicial es cero o muy chica."

    answer = (
        f"Te muestro la evolución de {metric} para {subject} en las últimas semanas. {summary}"
    )

    return QueryResult(
        answer=answer,
        table=table,
        chart_spec={
            "type": "line",
            "x": "WEEK_NUM",
            "y": metric,
            "title": f"Evolución de {metric} - {subject}",
        },
        suggestions=[
            f"Compará {metric} entre segmentos en {country or 'México'}",
            f"Mostrá zonas con alto {metric}",
        ],
    )


def _multivariable_query(prompt: str, metrics_df: pd.DataFrame) -> Optional[QueryResult]:
    text = _normalize(prompt)

    has_lead = "lead penetration" in text
    has_perfect = ("perfect order" in text or "perfect orders" in text)

    multivar_clues = [
        "alto", "alta", "bajo", "baja",
        "qué zonas", "que zonas",
        "compara que zonas", "compará que zonas",
    ]

    if not (has_lead and has_perfect):
        return None

    if not any(clue in text for clue in multivar_clues):
        return None

    latest = metrics_df[metrics_df["WEEK_NUM"] == 0].copy()

    pivot = latest.pivot_table(
        index=["COUNTRY", "CITY", "ZONE"],
        columns="METRIC",
        values="VALUE",
        aggfunc="mean",
    ).reset_index()

    if "Lead Penetration" not in pivot.columns or "Perfect Orders" not in pivot.columns:
        return None

    high_threshold = pivot["Lead Penetration"].quantile(0.75)
    low_threshold = pivot["Perfect Orders"].quantile(0.25)

    result = pivot[
        (pivot["Lead Penetration"] >= high_threshold) &
        (pivot["Perfect Orders"] <= low_threshold)
    ].sort_values(["Lead Penetration", "Perfect Orders"], ascending=[False, True])

    if result.empty:
        return QueryResult(
            answer=(
                "No encontré zonas que combinen Lead Penetration alto con Perfect Orders bajo "
                "según los umbrales actuales."
            ),
            suggestions=[
                "Probá con otra combinación de métricas",
                "Mostrá el top 5 de Lead Penetration",
            ],
        )

    answer = (
        "Encontré zonas con Lead Penetration alto pero Perfect Orders bajo. "
        "Esto sugiere que la oferta está presente, pero la experiencia operativa no está acompañando al mismo nivel."
    )

    return QueryResult(
        answer=answer,
        table=result[["COUNTRY", "CITY", "ZONE", "Lead Penetration", "Perfect Orders"]].head(10),
        suggestions=[
            "Mostrá la evolución de Perfect Orders en una de esas zonas",
            "Compará esas zonas contra su benchmark",
        ],
    )
    text = _normalize(prompt)

    if "alto" not in text and "bajo" not in text:
        return None

    if "lead penetration" not in text or ("perfect order" not in text and "perfect orders" not in text):
        return None

    latest = metrics_df[metrics_df["WEEK_NUM"] == 0].copy()

    pivot = latest.pivot_table(
        index=["COUNTRY", "CITY", "ZONE"],
        columns="METRIC",
        values="VALUE",
        aggfunc="mean",
    ).reset_index()

    if "Lead Penetration" not in pivot.columns or "Perfect Orders" not in pivot.columns:
        return None

    high_threshold = pivot["Lead Penetration"].quantile(0.75)
    low_threshold = pivot["Perfect Orders"].quantile(0.25)

    result = pivot[
        (pivot["Lead Penetration"] >= high_threshold) &
        (pivot["Perfect Orders"] <= low_threshold)
    ].sort_values(["Lead Penetration", "Perfect Orders"], ascending=[False, True])

    if result.empty:
        return QueryResult(
            answer=(
                "No encontré zonas que combinen Lead Penetration alto con Perfect Orders bajo "
                "según los umbrales actuales."
            ),
            suggestions=[
                "Probá con otra combinación de métricas",
                "Mostrá el top 5 de Lead Penetration",
            ],
        )

    answer = (
        "Encontré zonas con Lead Penetration alto pero Perfect Orders bajo. "
        "Esto puede sugerir que la oferta está presente, pero la experiencia operativa no acompaña."
    )

    return QueryResult(
        answer=answer,
        table=result[["COUNTRY", "CITY", "ZONE", "Lead Penetration", "Perfect Orders"]].head(10),
        suggestions=[
            "Mostrá la evolución de Perfect Orders en una de esas zonas",
            "Compará esas zonas contra su benchmark",
        ],
    )


def _orders_growth_query(prompt: str, metrics_df: pd.DataFrame, orders_df: pd.DataFrame) -> Optional[QueryResult]:
    text = _normalize(prompt)

    growth_words = ["crecen", "crecimiento", "growing", "growth"]
    if not any(w in text for w in growth_words):
        return None

    pivot = orders_df.pivot_table(
        index=["COUNTRY", "CITY", "ZONE"],
        columns="WEEK_NUM",
        values="VALUE",
        aggfunc="sum",
    ).reset_index()

    if 0 not in pivot.columns or 5 not in pivot.columns:
        return None

    pivot = pivot[pivot[5] > 0].copy()
    pivot["ORDER_GROWTH_5W"] = (pivot[0] - pivot[5]) / pivot[5]

    top = pivot.sort_values("ORDER_GROWTH_5W", ascending=False).head(5).copy()

    if top.empty:
        return None

    answer = (
        "Estas son las zonas con mayor crecimiento de órdenes en las últimas 5 semanas. "
        "Como hipótesis de negocio, convendría revisar si el crecimiento está asociado a mejor surtido, "
        "expansión de cobertura, promociones o una mejora de conversión."
    )

    return QueryResult(
        answer=answer,
        table=top[["COUNTRY", "CITY", "ZONE", "ORDER_GROWTH_5W"]],
        suggestions=[
            "Cruzá estas zonas con Lead Penetration",
            "Mostrá oportunidades de crecimiento con baja penetración",
        ],
    )


def answer_query(prompt: str, metrics_df: pd.DataFrame, orders_df: pd.DataFrame) -> QueryResult:
    text = _normalize(prompt)

    help_words = [
        "qué más podés hacer",
        "que mas podes hacer",
        "ayuda",
        "help",
        "qué consultas soportás",
        "que consultas soportas",
        "qué podés hacer",
        "que podes hacer",
    ]
    if any(w in text for w in help_words):
        return _help_result()

    handlers = [
        lambda: _dataset_countries_query(prompt, metrics_df),
        lambda: _dataset_metrics_query(prompt, metrics_df),
        lambda: _comparison_zone_type_query(prompt, metrics_df),
        lambda: _top_n_query(prompt, metrics_df, orders_df),
        lambda: _average_by_country_query(prompt, metrics_df, orders_df),
        lambda: _trend_query(prompt, metrics_df, orders_df),
        lambda: _multivariable_query(prompt, metrics_df),
        lambda: _orders_growth_query(prompt, metrics_df, orders_df),
    ]

    for handler in handlers:
        result = handler()
        if result is not None:
            return result

    return _result_not_understood()