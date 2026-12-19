"""PDF research report and molecular image ZIP bundle generators."""

from __future__ import annotations

from datetime import datetime
from io import BytesIO
from pathlib import Path
import zipfile

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image as RLImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def generate_images_zip(mol_images: dict[str, bytes]) -> bytes:
    """Bundle all molecular structure PNG bytes into an in-memory ZIP archive."""
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, png_bytes in mol_images.items():
            safe_name = name.strip().lower().replace(" ", "_")
            zf.writestr(f"{safe_name}.png", png_bytes)
    return buf.getvalue()


def generate_pdf_report(
    df: pd.DataFrame,
    summary_chart_png: bytes,
    light_mol_images: dict[str, bytes],
    out_path: str | Path | None = None,
) -> bytes:
    """Build a structured multi-page PDF research report using ReportLab."""
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=1.6 * cm,
        rightMargin=1.6 * cm,
        topMargin=1.6 * cm,
        bottomMargin=1.6 * cm,
        title="DRUGSCAPE – Drug-Likeness Research Report",
        author="DRUGSCAPE RDKit Platform",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DSTitle",
        parent=styles["Title"],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#1E1B4B"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "DSSubtitle",
        parent=styles["Normal"],
        fontSize=10.5,
        textColor=colors.HexColor("#4C1D95"),
        spaceAfter=14,
    )
    h2_style = ParagraphStyle(
        "DSH2",
        parent=styles["Heading2"],
        fontSize=13.5,
        textColor=colors.HexColor("#312E81"),
        spaceBefore=10,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "DSBody",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=6,
    )
    mono_style = ParagraphStyle(
        "DSMono",
        parent=styles["Code"],
        fontSize=7.8,
        leading=10,
        textColor=colors.HexColor("#1E293B"),
    )

    total = len(df)
    passed = int((df["Lipinski_Status"] == "PASS").sum())
    failed = total - passed
    pass_rate = (passed / total * 100.0) if total else 0.0
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    story = [
        Paragraph("DRUGSCAPE – Drug-Likeness Analysis Report", title_style),
        Paragraph(
            f"Computational Cheminformatics Evaluation via RDKit | Generated {generated_at}",
            subtitle_style,
        ),
        Paragraph("1. Executive Summary", h2_style),
        Paragraph(
            f"This report evaluates <b>{total}</b> clinically approved medicines against "
            "<b>Lipinski's Rule of Five</b> (MW ≤ 500 Da, LogP ≤ 5, HBD ≤ 5, HBA ≤ 10) "
            "using verified canonical SMILES and live RDKit descriptor calculations. "
            f"Overall compliance: <b>{passed}/{total} PASS ({pass_rate:.1f}%)</b> and "
            f"<b>{failed}/{total} FAIL</b>.",
            body_style,
        ),
        Spacer(1, 0.25 * cm),
        Paragraph("2. Comparative Lipinski Evaluation Table", h2_style),
    ]

    table_data = [["Medicine", "Formula", "MW (Da)", "LogP", "HBD", "HBA", "Violations", "Status"]]
    status_row_styles = []
    for idx, (_, row) in enumerate(df.iterrows(), start=1):
        status = str(row["Lipinski_Status"])
        table_data.append(
            [
                str(row["Medicine_Name"]),
                str(row["Molecular_Formula"]),
                f"{float(row['Molecular_Weight']):.2f}",
                f"{float(row['LogP']):.2f}",
                str(int(row["HBD"])),
                str(int(row["HBA"])),
                str(int(row["Rule_Violations"])),
                status,
            ]
        )
        bg = colors.HexColor("#DCFCE7") if status == "PASS" else colors.HexColor("#FEE2E2")
        fg = colors.HexColor("#166534") if status == "PASS" else colors.HexColor("#991B1B")
        status_row_styles.append(("BACKGROUND", (-1, idx), (-1, idx), bg))
        status_row_styles.append(("TEXTCOLOR", (-1, idx), (-1, idx), fg))
        status_row_styles.append(("FONTNAME", (-1, idx), (-1, idx), "Helvetica-Bold"))

    summary_table = Table(
        table_data,
        colWidths=[2.9 * cm, 2.7 * cm, 2.1 * cm, 1.7 * cm, 1.5 * cm, 1.5 * cm, 2.1 * cm, 2.0 * cm],
        repeatRows=1,
    )
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E1B4B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("ALIGN", (2, 1), (-1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("ROWBACKGROUNDS", (0, 1), (-2, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                *status_row_styles,
            ]
        )
    )
    story.append(summary_table)
    story.append(Spacer(1, 0.4 * cm))

    story.append(Paragraph("3. Quantitative Descriptor Charts", h2_style))
    chart_img = RLImage(BytesIO(summary_chart_png), width=17.2 * cm, height=11.2 * cm)
    story.append(chart_img)
    story.append(PageBreak())

    story.append(Paragraph("4. Individual Compound Structures & Profiles", h2_style))
    for _, row in df.iterrows():
        name = str(row["Medicine_Name"])
        mol_png = light_mol_images.get(name)
        info_html = (
            f"<b>{name}</b> ({row['Therapeutic_Class']}) — <b>{row['Lipinski_Status']}</b><br/>"
            f"<b>Formula:</b> {row['Molecular_Formula']} | "
            f"<b>MW:</b> {row['Molecular_Weight']:.2f} Da | "
            f"<b>LogP:</b> {row['LogP']:.2f} | "
            f"<b>HBD:</b> {row['HBD']} | <b>HBA:</b> {row['HBA']} | "
            f"<b>TPSA:</b> {row['TPSA']:.2f} Å² | <b>QED:</b> {row['QED']:.3f}<br/>"
            f"<b>Violations ({row['Rule_Violations']}):</b> {row['Violated_Rules_Text']}<br/>"
            f"<b>Assessment:</b> {row['Drug_Likeness_Result']}"
        )
        left_cell = RLImage(BytesIO(mol_png), width=4.6 * cm, height=3.2 * cm) if mol_png else Paragraph("N/A", body_style)
        right_cell = [Paragraph(info_html, body_style), Paragraph(f"SMILES: {row['Canonical_SMILES']}", mono_style)]
        card_table = Table([[left_cell, right_cell]], colWidths=[5.0 * cm, 12.2 * cm])
        card_table.setStyle(
            TableStyle(
                [
                    ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#CBD5E1")),
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(card_table)
        story.append(Spacer(1, 0.22 * cm))

    doc.build(story)
    pdf_bytes = buf.getvalue()

    if out_path is not None:
        target = Path(out_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(pdf_bytes)

    return pdf_bytes
