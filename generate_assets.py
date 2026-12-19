"""Utility script to pre-generate RDKit molecular images and PDF/CSV reports."""

from pathlib import Path

from drugscape import (
    analyze_dataset,
    ensure_molecule_images,
    generate_matplotlib_summary_png,
    generate_pdf_report,
)


def main() -> None:
    root = Path(__file__).resolve().parent
    df = analyze_dataset(root / "medicines.csv", strict_mode=False)
    ensure_molecule_images(df, root / "molecular_images", dark_bg=True)

    light_images: dict[str, bytes] = {}
    from drugscape.analyzer import render_molecule_png

    for _, row in df.iterrows():
        light_images[row["Medicine_Name"]] = render_molecule_png(
            row["Canonical_SMILES"], size=(500, 350), dark_bg=False
        )

    chart_png = generate_matplotlib_summary_png(df)
    reports_dir = root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    export_df = df.drop(columns=["Violated_Rules", "Rule_Status"], errors="ignore")
    export_df.to_csv(reports_dir / "drugscape_lipinski_results.csv", index=False)
    generate_pdf_report(
        df=df,
        summary_chart_png=chart_png,
        light_mol_images=light_images,
        out_path=reports_dir / "DRUGSCAPE_Lipinski_Report.pdf",
    )
    print(f"Generated images and reports for {len(df)} medicines.")


if __name__ == "__main__":
    main()
