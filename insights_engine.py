from __future__ import annotations

from dataclasses import dataclass
from typing import List

import pandas as pd


@dataclass
class Insight:
    title: str
    finding: str
    impact: str
    recommendation: str
    priority: int = 3
    category: str = "general"
    dedupe_key: str = ""


def _safe_pct_change(current: float, previous: float, min_base: float = 0.05):
    if pd.isna(current) or pd.isna(previous):
        return None
    if abs(previous) < min_base:
        return None
    return ((current - previous) / abs(previous)) * 100


def _safe_abs_change(current: float, previous: float):
    if pd.isna(current) or pd.isna(previous):
        return None
    return current - previous


def _format_metric(metric: str) -> str:
    return metric.strip()


def _format_zone(row) -> str:
    parts = [
        str(row.get("COUNTRY", "")).strip(),
        str(row.get("CITY", "")).strip(),
        str(row.get("ZONE", "")).strip(),
    ]
    return " - ".join([p for p in parts if p])


def _latest_metric_rows(metrics_df: pd.DataFrame) -> pd.DataFrame:
    return metrics_df[metrics_df["WEEK_NUM"] == 0].copy()


def _dedupe_insights(insights: List[Insight]) -> List[Insight]:
    seen = set()
    out = []

    for ins in sorted(insights, key=lambda x: (x.priority, x.title)):
        key = ins.dedupe_key or f"{ins.title}|{ins.finding}"
        if key in seen:
            continue
        seen.add(key)
        out.append(ins)

    return out


def _detect_abrupt_changes(metrics_df: pd.DataFrame) -> List[Insight]:
    insights = []

    pivot = metrics_df.pivot_table(
        index=["COUNTRY", "CITY", "ZONE", "ZONE_TYPE", "ZONE_PRIORITIZATION", "METRIC"],
        columns="WEEK_NUM",
        values="VALUE",
        aggfunc="mean",
    ).reset_index()

    if 0 not in pivot.columns or 1 not in pivot.columns:
        return insights

    for _, row in pivot.iterrows():
        current = row.get(0)
        prev = row.get(1)
        pct = _safe_pct_change(current, prev)

        if pct is None:
            continue
        if abs(pct) < 10:
            continue
        if abs(pct) > 300:
            continue

        zone_label = _format_zone(row)
        metric = _format_metric(row["METRIC"])
        direction = "mejoró" if pct > 0 else "empeoró"

        insights.append(
            Insight(
                title=f"Cambio abrupto en {metric}",
                finding=(
                    f"{zone_label} {direction} {abs(pct):.1f}% frente a la semana anterior "
                    f"en la métrica {metric}."
                ),
                impact=(
                    "Un cambio semanal superior al 10% suele indicar una intervención operativa, "
                    "una variación fuerte de oferta/demanda o una posible inconsistencia en la medición."
                ),
                recommendation=(
                    f"Revisar qué cambió en {zone_label}: surtido, disponibilidad, incentivos, "
                    f"logística o incidentes operativos vinculados a {metric}."
                ),
                priority=1 if abs(pct) >= 20 else 2,
                category="anomaly",
                dedupe_key=f"abrupt|{zone_label}|{metric}",
            )
        )

    return insights


def _detect_sustained_deterioration(metrics_df: pd.DataFrame) -> List[Insight]:
    insights = []

    grouped = metrics_df.sort_values("WEEK_NUM").groupby(
        ["COUNTRY", "CITY", "ZONE", "ZONE_TYPE", "ZONE_PRIORITIZATION", "METRIC"]
    )

    for keys, group in grouped:
        group = group.sort_values("WEEK_NUM", ascending=False).copy()

        if len(group) < 4:
            continue

        values = group["VALUE"].tolist()[:4]
        if any(pd.isna(v) for v in values):
            continue

        deterioration_streak = (
            values[0] < values[1] and
            values[1] < values[2] and
            values[2] < values[3]
        )

        if not deterioration_streak:
            continue

        current = values[0]
        older = values[3]
        pct = _safe_pct_change(current, older)

        if pct is None:
            drop_text = f"una caída absoluta de {(current - older):.3f}"
        else:
            if abs(pct) > 300:
                continue
            drop_text = f"una caída acumulada de {abs(pct):.1f}%"

        country, city, zone, _, _, metric = keys
        zone_label = " - ".join([str(country), str(city), str(zone)])

        insights.append(
            Insight(
                title=f"Deterioro sostenido en {metric}",
                finding=(
                    f"{zone_label} viene deteriorándose hace 4 semanas consecutivas en {metric}, "
                    f"con {drop_text}."
                ),
                impact=(
                    "Los deterioros consecutivos suelen ser más relevantes que una anomalía puntual, "
                    "porque sugieren un problema estructural y no solo coyuntural."
                ),
                recommendation=(
                    f"Priorizar un plan corto de recuperación para {zone_label} y monitorear semanalmente "
                    f"la evolución de {metric} con responsables claros."
                ),
                priority=1,
                category="trend",
                dedupe_key=f"deterioration|{zone_label}|{metric}",
            )
        )

    return insights


def _detect_benchmarking_gaps(metrics_df: pd.DataFrame) -> List[Insight]:
    insights = []

    latest = _latest_metric_rows(metrics_df)

    for metric in latest["METRIC"].dropna().unique():
        dfm = latest[latest["METRIC"] == metric].copy()
        if dfm.empty:
            continue

        peer_avg = (
            dfm.groupby(["COUNTRY", "ZONE_TYPE"], as_index=False)["VALUE"]
            .mean()
            .rename(columns={"VALUE": "PEER_AVG"})
        )

        merged = dfm.merge(peer_avg, on=["COUNTRY", "ZONE_TYPE"], how="left")
        merged["GAP"] = merged["VALUE"] - merged["PEER_AVG"]

        worst = merged.sort_values("GAP").head(3)

        for _, row in worst.iterrows():
            if pd.isna(row["GAP"]):
                continue
            if row["GAP"] >= -0.03:
                continue

            zone_label = _format_zone(row)

            insights.append(
                Insight(
                    title=f"Brecha contra benchmark en {metric}",
                    finding=(
                        f"{zone_label} rinde por debajo del promedio de su grupo comparable "
                        f"({row['COUNTRY']} / {row['ZONE_TYPE']}) en la métrica {metric}."
                    ),
                    impact=(
                        "Compararse contra zonas similares permite detectar oportunidades reales de ejecución, "
                        "sin mezclar contextos operativos muy distintos."
                    ),
                    recommendation=(
                        f"Tomar como referencia las zonas líderes del mismo país y segmento para entender "
                        f"qué prácticas podrían replicarse en {zone_label}."
                    ),
                    priority=2,
                    category="benchmark",
                    dedupe_key=f"benchmark|{zone_label}|{metric}",
                )
            )

    return insights


def _detect_correlations(metrics_df: pd.DataFrame) -> List[Insight]:
    insights = []

    latest = _latest_metric_rows(metrics_df)

    pivot = latest.pivot_table(
        index=["COUNTRY", "CITY", "ZONE"],
        columns="METRIC",
        values="VALUE",
        aggfunc="mean",
    ).reset_index()

    candidate_pairs = [
        ("Lead Penetration", "Perfect Orders"),
        ("Lead Penetration", "Gross Profit UE"),
        ("Perfect Orders", "Gross Profit UE"),
        ("Pro Adoption", "MLTV Top Verticals Adoption"),
    ]

    for m1, m2 in candidate_pairs:
        if m1 not in pivot.columns or m2 not in pivot.columns:
            continue

        clean = pivot[[m1, m2]].dropna()
        if len(clean) < 8:
            continue

        corr = clean[m1].corr(clean[m2])
        if pd.isna(corr):
            continue
        if abs(corr) < 0.45:
            continue

        direction = "positiva" if corr > 0 else "negativa"

        insights.append(
            Insight(
                title=f"Relación relevante entre {m1} y {m2}",
                finding=(
                    f"Se observa una correlación {direction} de {corr:.2f} entre {m1} y {m2} "
                    f"en la semana actual."
                ),
                impact=(
                    "Esto sugiere que mejorar una de estas métricas podría tener efecto indirecto sobre la otra, "
                    "o al menos ayudar a priorizar el diagnóstico."
                ),
                recommendation=(
                    f"Incluir {m1} y {m2} en un mismo análisis operativo para validar causalidad "
                    f"y priorizar palancas de mejora."
                ),
                priority=3,
                category="correlation",
                dedupe_key=f"corr|{m1}|{m2}",
            )
        )

    return insights


def _detect_growth_opportunities(metrics_df: pd.DataFrame, orders_df: pd.DataFrame) -> List[Insight]:
    insights = []

    latest_lead = metrics_df[
        (metrics_df["METRIC"] == "Lead Penetration") & (metrics_df["WEEK_NUM"] == 0)
    ].copy()

    if latest_lead.empty:
        return insights

    lead = (
        latest_lead.groupby(["COUNTRY", "CITY", "ZONE"], as_index=False)["VALUE"]
        .mean()
        .rename(columns={"VALUE": "LEAD_PEN"})
    )

    pivot_orders = orders_df.pivot_table(
        index=["COUNTRY", "CITY", "ZONE"],
        columns="WEEK_NUM",
        values="VALUE",
        aggfunc="sum",
    ).reset_index()

    if 0 not in pivot_orders.columns or 5 not in pivot_orders.columns:
        return insights

    merged = lead.merge(pivot_orders, on=["COUNTRY", "CITY", "ZONE"], how="inner").copy()
    merged = merged[merged[5] > 0].copy()

    merged["ORDER_GROWTH_5W"] = (merged[0] - merged[5]) / merged[5]

    lead_threshold = merged["LEAD_PEN"].quantile(0.35)
    growth_threshold = merged["ORDER_GROWTH_5W"].quantile(0.80)

    target = merged[
        (merged["ORDER_GROWTH_5W"] >= growth_threshold) &
        (merged["LEAD_PEN"] <= lead_threshold)
    ].sort_values("ORDER_GROWTH_5W", ascending=False).head(5)

    for _, row in target.iterrows():
        if abs(row["ORDER_GROWTH_5W"]) > 3:
            continue

        zone_label = " - ".join([str(row["COUNTRY"]), str(row["CITY"]), str(row["ZONE"])])

        insights.append(
            Insight(
                title="Crecimiento de demanda con penetración baja",
                finding=(
                    f"{zone_label} crece {row['ORDER_GROWTH_5W']*100:.1f}% en órdenes en 5 semanas, "
                    "pero sigue mostrando una penetración de leads relativamente baja."
                ),
                impact=(
                    "La demanda está creciendo, pero una baja penetración puede limitar la profundidad de oferta, "
                    "la conversión y la sostenibilidad del crecimiento."
                ),
                recommendation=(
                    f"Priorizar expansión de surtido, captura de leads y mejora de cobertura comercial en {zone_label} "
                    "antes de que el crecimiento se estanque."
                ),
                priority=1,
                category="opportunity",
                dedupe_key=f"growth_opportunity|{zone_label}",
            )
        )

    return insights


def generate_insights(metrics_df: pd.DataFrame, orders_df: pd.DataFrame) -> List[Insight]:
    insights: List[Insight] = []

    insights.extend(_detect_abrupt_changes(metrics_df))
    insights.extend(_detect_sustained_deterioration(metrics_df))
    insights.extend(_detect_benchmarking_gaps(metrics_df))
    insights.extend(_detect_correlations(metrics_df))
    insights.extend(_detect_growth_opportunities(metrics_df, orders_df))

    insights = _dedupe_insights(insights)
    insights = sorted(insights, key=lambda x: (x.priority, x.title))

    selected = []
    used_categories = set()
    used_titles = set()

    for ins in insights:
        if ins.category not in used_categories:
            selected.append(ins)
            used_categories.add(ins.category)
            used_titles.add(ins.title.lower())
        if len(selected) >= 5:
            break

    if len(selected) < 5:
        for ins in insights:
            if ins in selected:
                continue
            if ins.title.lower() in used_titles:
                continue
            selected.append(ins)
            used_titles.add(ins.title.lower())
            if len(selected) >= 5:
                break

    return selected


def insights_to_markdown(insights: List[Insight]) -> str:
    lines = [
        "# Reporte ejecutivo de insights operativos",
        "",
        "## Resumen ejecutivo",
        "",
    ]

    top = insights[:5]
    if not top:
        lines.append("- No se detectaron insights relevantes con los umbrales actuales.")
        return "\n".join(lines)

    for idx, ins in enumerate(top, 1):
        lines.append(f"### {idx}. {ins.title}")
        lines.append(f"- **Hallazgo:** {ins.finding}")
        lines.append(f"- **Impacto:** {ins.impact}")
        lines.append(f"- **Recomendación:** {ins.recommendation}")
        lines.append("")

    lines.append("## Detalle completo")
    lines.append("")

    for ins in insights:
        lines.append(f"### {ins.title}")
        lines.append(f"- **Categoría:** {ins.category}")
        lines.append(f"- **Hallazgo:** {ins.finding}")
        lines.append(f"- **Impacto:** {ins.impact}")
        lines.append(f"- **Recomendación:** {ins.recommendation}")
        lines.append("")

    return "\n".join(lines)