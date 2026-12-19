"""Interactive Plotly charts and publication-grade Matplotlib visualizations."""

from __future__ import annotations

from io import BytesIO
from typing import Iterable

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go

PALETTE = {
    "bg": "#080B1F",
    "card": "#11162E",
    "primary": "#8B5CF6",
    "accent": "#00E5FF",
    "secondary": "#C4B5FD",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "pass": "#10B981",
    "fail": "#EF4444",
}


def _apply_dark_layout(fig: go.Figure, title: str, height: int = 410) -> go.Figure:
    """Apply consistent Midnight Violet & Deep Navy styling to Plotly figures."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=17, color=PALETTE["text"], family="Space Grotesk, sans-serif")),
        paper_bgcolor="rgba(17, 22, 46, 0.72)",
        plot_bgcolor="rgba(8, 11, 31, 0.65)",
        font=dict(color=PALETTE["text"], family="Inter, sans-serif"),
        height=height,
        margin=dict(l=48, r=28, t=58, b=52),
        xaxis=dict(gridcolor="rgba(139, 92, 246, 0.14)", zerolinecolor="rgba(139, 92, 246, 0.25)"),
        yaxis=dict(gridcolor="rgba(139, 92, 246, 0.14)", zerolinecolor="rgba(139, 92, 246, 0.25)"),
        legend=dict(
            bgcolor="rgba(17, 22, 46, 0.7)",
            bordercolor="rgba(139, 92, 246, 0.3)",
            borderwidth=1,
        ),
    )
    return fig


def _status_colors(df: pd.DataFrame) -> list[str]:
    return [PALETTE["pass"] if s == "PASS" else PALETTE["fail"] for s in df["Lipinski_Status"]]


def plot_mw_comparison(df: pd.DataFrame) -> go.Figure:
    """Bar chart comparing Molecular Weight (Da) against the 500 Da Lipinski limit."""
    ordered = df.sort_values("Molecular_Weight", ascending=True)
    fig = go.Figure(
        data=[
            go.Bar(
                x=ordered["Medicine_Name"],
                y=ordered["Molecular_Weight"],
                marker=dict(
                    color=_status_colors(ordered),
                    line=dict(color="rgba(248,250,252,0.3)", width=1),
                ),
                text=[f"{v:.1f}" for v in ordered["Molecular_Weight"]],
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>MW: %{y:.2f} Da<extra></extra>",
            )
        ]
    )
    fig.add_hline(
        y=500,
        line_dash="dash",
        line_color=PALETTE["accent"],
        annotation_text="Lipinski Limit: 500 Da",
        annotation_position="top left",
        annotation_font_color=PALETTE["accent"],
    )
    fig.update_yaxes(title_text="Molecular Weight (Da)", range=[0, max(620, float(ordered["Molecular_Weight"].max()) * 1.16)])
    fig.update_xaxes(tickangle=-25)
    return _apply_dark_layout(fig, "Molecular Weight Comparison vs. 500 Da Threshold")


def plot_logp_comparison(df: pd.DataFrame) -> go.Figure:
    """Bar chart comparing Wildman-Crippen LogP against the Lipinski LogP <= 5 limit."""
    ordered = df.sort_values("LogP", ascending=True)
    fig = go.Figure(
        data=[
            go.Bar(
                x=ordered["Medicine_Name"],
                y=ordered["LogP"],
                marker=dict(
                    color=[PALETTE["fail"] if v > 5 else PALETTE["primary"] for v in ordered["LogP"]],
                    line=dict(color="rgba(0,229,255,0.45)", width=1),
                ),
                text=[f"{v:.2f}" for v in ordered["LogP"]],
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>LogP: %{y:.2f}<extra></extra>",
            )
        ]
    )
    fig.add_hline(
        y=5.0,
        line_dash="dash",
        line_color=PALETTE["accent"],
        annotation_text="Lipinski Limit: LogP ≤ 5",
        annotation_position="top left",
        annotation_font_color=PALETTE["accent"],
    )
    fig.update_yaxes(title_text="LogP (Lipophilicity)", range=[min(-2.0, float(ordered["LogP"].min()) - 0.8), max(7.2, float(ordered["LogP"].max()) + 1.1)])
    fig.update_xaxes(tickangle=-25)
    return _apply_dark_layout(fig, "Lipophilicity (LogP) Comparison vs. Threshold (5.0)")


def plot_hbd_hba_comparison(df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart of Hydrogen Bond Donors (HBD) and Acceptors (HBA)."""
    fig = go.Figure(
        data=[
            go.Bar(
                name="HBD (Limit ≤ 5)",
                x=df["Medicine_Name"],
                y=df["HBD"],
                marker_color=PALETTE["accent"],
                text=df["HBD"],
                textposition="outside",
            ),
            go.Bar(
                name="HBA (Limit ≤ 10)",
                x=df["Medicine_Name"],
                y=df["HBA"],
                marker_color=PALETTE["primary"],
                text=df["HBA"],
                textposition="outside",
            ),
        ]
    )
    fig.add_hline(y=5, line_dash="dot", line_color=PALETTE["accent"], annotation_text="HBD Max (5)", annotation_font_color=PALETTE["accent"])
    fig.add_hline(y=10, line_dash="dash", line_color=PALETTE["secondary"], annotation_text="HBA Max (10)", annotation_font_color=PALETTE["secondary"])
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text="Hydrogen Bond Count", range=[0, max(12, int(df["HBA"].max()) + 2.5)])
    fig.update_xaxes(tickangle=-25)
    return _apply_dark_layout(fig, "Hydrogen Bond Donors (HBD) & Acceptors (HBA)")


def plot_pass_fail_donut(df: pd.DataFrame) -> go.Figure:
    """Donut chart summarizing overall Lipinski PASS vs FAIL distribution."""
    counts = df["Lipinski_Status"].value_counts()
    labels = ["PASS", "FAIL"]
    values = [int(counts.get("PASS", 0)), int(counts.get("FAIL", 0))]
    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.62,
                marker=dict(
                    colors=[PALETTE["pass"], PALETTE["fail"]],
                    line=dict(color=PALETTE["bg"], width=3),
                ),
                textinfo="label+value+percent",
                textfont=dict(size=13, color=PALETTE["text"]),
            )
        ]
    )
    total = len(df)
    pass_rate = (values[0] / total * 100.0) if total else 0.0
    fig.add_annotation(
        text=f"<b>{pass_rate:.0f}%</b><br>Pass Rate",
        x=0.5,
        y=0.5,
        font=dict(size=16, color=PALETTE["text"]),
        showarrow=False,
    )
    return _apply_dark_layout(fig, "Lipinski Rule of Five: PASS vs. FAIL Distribution", height=390)


def plot_chemical_space_scatter(df: pd.DataFrame) -> go.Figure:
    """2D Chemical Space plot (MW vs LogP) highlighting the compliant oral drug-like region."""
    fig = go.Figure()
    fig.add_shape(
        type="rect",
        x0=0,
        y0=-2.5,
        x1=500,
        y1=5.0,
        fillcolor="rgba(16, 185, 129, 0.09)",
        line=dict(color="rgba(0, 229, 255, 0.55)", dash="dash", width=1.5),
    )
    for status, color in [("PASS", PALETTE["pass"]), ("FAIL", PALETTE["fail"])]:
        sub = df[df["Lipinski_Status"] == status]
        if sub.empty:
            continue
        fig.add_trace(
            go.Scatter(
                x=sub["Molecular_Weight"],
                y=sub["LogP"],
                mode="markers+text",
                name=f"Lipinski {status}",
                text=sub["Medicine_Name"],
                textposition="top center",
                textfont=dict(size=11, color=PALETTE["text"]),
                marker=dict(
                    size=np.clip(sub["QED"] * 28, 12, 28),
                    color=color,
                    line=dict(color="#F8FAFC", width=1.3),
                    opacity=0.92,
                ),
                customdata=np.stack([sub["HBD"], sub["HBA"], sub["QED"], sub["Rule_Violations"]], axis=-1),
                hovertemplate=(
                    "<b>%{text}</b><br>MW: %{x:.2f} Da<br>LogP: %{y:.2f}<br>"
                    "HBD: %{customdata[0]} | HBA: %{customdata[1]}<br>"
                    "QED: %{customdata[2]:.3f} | Violations: %{customdata[3]}<extra></extra>"
                ),
            )
        )
    fig.add_annotation(
        x=250,
        y=4.65,
        text="Lipinski Oral Drug-Like Zone (MW ≤ 500, LogP ≤ 5)",
        showarrow=False,
        font=dict(color=PALETTE["accent"], size=11),
    )
    fig.update_xaxes(title_text="Molecular Weight (Da)", range=[80, max(620, float(df["Molecular_Weight"].max()) + 60)])
    fig.update_yaxes(title_text="LogP", range=[-2.2, max(7.2, float(df["LogP"].max()) + 0.9)])
    return _apply_dark_layout(fig, "Overall Drug-Likeness Chemical Space (Bubble Size = QED)", height=440)


def plot_lipinski_radar(df: pd.DataFrame, medicine_names: Iterable[str]) -> go.Figure:
    """Normalized radar plot comparing selected medicines against Lipinski limits (1.0 = limit)."""
    categories = ["MW / 500", "LogP / 5", "HBD / 5", "HBA / 10", "MW / 500"]
    fig = go.Figure()

    # Threshold reference ring at 1.0
    fig.add_trace(
        go.Scatterpolar(
            r=[1.0, 1.0, 1.0, 1.0, 1.0],
            theta=categories,
            fill="toself",
            fillcolor="rgba(0, 229, 255, 0.06)",
            line=dict(color=PALETTE["accent"], dash="dash", width=1.6),
            name="Lipinski Threshold (1.0)",
        )
    )

    colors = [PALETTE["primary"], "#F472B6", PALETTE["pass"], "#FBBF24", "#38BDF8"]
    selected = df[df["Medicine_Name"].isin(list(medicine_names))]
    for idx, (_, row) in enumerate(selected.iterrows()):
        vals = [
            round(float(row["Molecular_Weight"]) / 500.0, 3),
            round(max(0.0, float(row["LogP"])) / 5.0, 3),
            round(float(row["HBD"]) / 5.0, 3),
            round(float(row["HBA"]) / 10.0, 3),
        ]
        vals.append(vals[0])
        color = colors[idx % len(colors)]
        fig.add_trace(
            go.Scatterpolar(
                r=vals,
                theta=categories,
                fill="toself",
                opacity=0.65,
                line=dict(color=color, width=2.2),
                name=str(row["Medicine_Name"]),
            )
        )

    fig.update_layout(
        title=dict(text="Normalized Lipinski Profile Radar (≤ 1.0 = Compliant)", font=dict(size=16, color=PALETTE["text"])),
        paper_bgcolor="rgba(17, 22, 46, 0.72)",
        font=dict(color=PALETTE["text"]),
        height=430,
        polar=dict(
            bgcolor="rgba(8, 11, 31, 0.72)",
            radialaxis=dict(visible=True, range=[0, 1.45], gridcolor="rgba(139,92,246,0.22)", tickfont=dict(size=10)),
            angularaxis=dict(gridcolor="rgba(139,92,246,0.22)"),
        ),
        legend=dict(bgcolor="rgba(17, 22, 46, 0.75)", bordercolor="rgba(139, 92, 246, 0.3)", borderwidth=1),
    )
    return fig


def generate_matplotlib_summary_png(df: pd.DataFrame) -> bytes:
    """Create a 2x2 publication-grade Matplotlib summary figure as PNG bytes."""
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5), dpi=160)
    fig.patch.set_facecolor("#080B1F")

    names = df["Medicine_Name"].tolist()
    x = np.arange(len(names))
    colors = ["#10B981" if s == "PASS" else "#EF4444" for s in df["Lipinski_Status"]]

    for ax in axes.flat:
        ax.set_facecolor("#11162E")
        ax.tick_params(colors="#E2E8F0", labelsize=8.5)
        for spine in ax.spines.values():
            spine.set_color("#4C1D95")
        ax.grid(axis="y", linestyle=":", alpha=0.25, color="#C4B5FD")

    # 1. Molecular Weight
    ax0 = axes[0, 0]
    ax0.bar(x, df["Molecular_Weight"], color=colors, edgecolor="#080B1F")
    ax0.axhline(500, color="#00E5FF", linestyle="--", linewidth=1.4, label="500 Da Limit")
    ax0.set_title("Molecular Weight (Da)", color="#F8FAFC", fontsize=11, fontweight="bold")
    ax0.set_xticks(x)
    ax0.set_xticklabels(names, rotation=32, ha="right")
    ax0.legend(facecolor="#11162E", edgecolor="#8B5CF6", labelcolor="#F8FAFC", fontsize=8)

    # 2. LogP
    ax1 = axes[0, 1]
    logp_colors = ["#EF4444" if v > 5 else "#8B5CF6" for v in df["LogP"]]
    ax1.bar(x, df["LogP"], color=logp_colors, edgecolor="#080B1F")
    ax1.axhline(5.0, color="#00E5FF", linestyle="--", linewidth=1.4, label="LogP = 5 Limit")
    ax1.set_title("Lipophilicity (LogP)", color="#F8FAFC", fontsize=11, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(names, rotation=32, ha="right")
    ax1.legend(facecolor="#11162E", edgecolor="#8B5CF6", labelcolor="#F8FAFC", fontsize=8)

    # 3. HBD & HBA
    ax2 = axes[1, 0]
    w = 0.38
    ax2.bar(x - w / 2, df["HBD"], width=w, color="#00E5FF", label="HBD (≤ 5)")
    ax2.bar(x + w / 2, df["HBA"], width=w, color="#8B5CF6", label="HBA (≤ 10)")
    ax2.axhline(5, color="#00E5FF", linestyle=":", linewidth=1.1)
    ax2.axhline(10, color="#C4B5FD", linestyle="--", linewidth=1.1)
    ax2.set_title("Hydrogen Bond Donors & Acceptors", color="#F8FAFC", fontsize=11, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(names, rotation=32, ha="right")
    ax2.legend(facecolor="#11162E", edgecolor="#8B5CF6", labelcolor="#F8FAFC", fontsize=8)

    # 4. PASS vs FAIL
    ax3 = axes[1, 1]
    counts = df["Lipinski_Status"].value_counts()
    pass_cnt = int(counts.get("PASS", 0))
    fail_cnt = int(counts.get("FAIL", 0))
    ax3.pie(
        [pass_cnt, fail_cnt],
        labels=[f"PASS ({pass_cnt})", f"FAIL ({fail_cnt})"],
        colors=["#10B981", "#EF4444"],
        autopct="%1.1f%%",
        startangle=140,
        textprops={"color": "#F8FAFC", "fontsize": 10, "fontweight": "bold"},
        wedgeprops={"edgecolor": "#080B1F", "linewidth": 2},
    )
    ax3.set_title("Overall Lipinski Compliance", color="#F8FAFC", fontsize=11, fontweight="bold")

    fig.suptitle(
        "DRUGSCAPE – RDKit Lipinski Rule of Five Comparative Analysis",
        color="#00E5FF",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )
    fig.tight_layout(rect=[0, 0.01, 1, 0.94])

    buf = BytesIO()
    fig.savefig(buf, format="PNG", facecolor=fig.get_facecolor())
    plt.close(fig)
    return buf.getvalue()
