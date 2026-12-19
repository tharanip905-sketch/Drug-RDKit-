"""DRUGSCAPE – Drug-Likeness Analyzer with RDKit."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT_DIR / "assets"
IMAGES_DIR = ROOT_DIR / "molecular_images"
REPORTS_DIR = ROOT_DIR / "reports"
DATA_PATH = ROOT_DIR / "medicines.csv"

st.set_page_config(
    page_title="DRUGSCAPE – Drug-Likeness Analyzer with RDKit",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

try:
    from drugscape import (
        LIPINSKI_RULES,
        analyze_dataset,
        analyze_smiles,
        ensure_molecule_images,
        generate_images_zip,
        generate_matplotlib_summary_png,
        generate_pdf_report,
        plot_chemical_space_scatter,
        plot_hbd_hba_comparison,
        plot_lipinski_radar,
        plot_logp_comparison,
        plot_mw_comparison,
        plot_pass_fail_donut,
        render_molecule_png,
    )
    from drugscape.content import CUSTOM_EXAMPLES, EDUCATIONAL_TOPICS, TECH_STACK

    RDKIT_AVAILABLE = True
    RDKIT_IMPORT_ERROR = ""
except Exception as exc:  # pragma: no cover
    RDKIT_AVAILABLE = False
    RDKIT_IMPORT_ERROR = str(exc)


def _inject_theme() -> None:
    css_file = ASSETS_DIR / "custom.css"
    if css_file.exists():
        st.markdown(f"<style>{css_file.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def _load_svg(filename: str) -> str:
    path = ASSETS_DIR / filename
    return path.read_text(encoding="utf-8") if path.exists() else ""


@st.cache_data(show_spinner=False)
def _cached_analysis(strict_mode: bool) -> pd.DataFrame:
    df = analyze_dataset(DATA_PATH, strict_mode=strict_mode)
    ensure_molecule_images(df, IMAGES_DIR, dark_bg=True)
    return df


@st.cache_data(show_spinner=False)
def _cached_dark_images(df_records: list[dict[str, Any]]) -> dict[str, bytes]:
    return {
        row["Medicine_Name"]: render_molecule_png(row["Canonical_SMILES"], size=(560, 400), dark_bg=True)
        for row in df_records
    }


@st.cache_data(show_spinner=False)
def _cached_light_images(df_records: list[dict[str, Any]]) -> dict[str, bytes]:
    return {
        row["Medicine_Name"]: render_molecule_png(row["Canonical_SMILES"], size=(520, 360), dark_bg=False)
        for row in df_records
    }


def _kpi_card(label: str, value: str, sub: str) -> str:
    return (
        f'<div class="ds-kpi">'
        f'<div class="ds-kpi-label">{label}</div>'
        f'<div class="ds-kpi-value">{value}</div>'
        f'<div class="ds-kpi-sub">{sub}</div>'
        f"</div>"
    )


def _status_badge(status: str) -> str:
    cls = "ds-badge-pass" if status == "PASS" else "ds-badge-fail"
    return f'<span class="{cls}">{status}</span>'


def _render_rule_breakdown(record: dict[str, Any]) -> None:
    cols = st.columns(4)
    rule_status = record["Rule_Status"]
    for col, rule in zip(cols, LIPINSKI_RULES):
        key = rule["key"]
        passed = rule_status[key]
        val = record[key]
        unit = f" {rule['unit']}" if rule["unit"] else ""
        border_col = "#10B981" if passed else "#EF4444"
        badge = _status_badge("PASS" if passed else "FAIL")
        col.markdown(
            f"""
            <div class="ds-card" style="border-color:{border_col}; padding:1rem;">
                <div style="font-size:0.78rem; color:#C4B5FD; font-weight:600;">{rule['label']}</div>
                <div style="font-size:1.45rem; font-weight:700; margin:0.3rem 0;">{val}{unit}</div>
                <div style="font-size:0.78rem; color:#94A3B8; margin-bottom:0.45rem;">Limit: {rule['rule_text']}</div>
                {badge}
            </div>
            """,
            unsafe_allow_html=True,
        )

    if record["Rule_Violations"] == 0:
        st.success(f"**Overall Drug-Likeness Result:** {record['Drug_Likeness_Result']}")
    elif record["Lipinski_Status"] == "PASS":
        st.warning(
            f"**Violations ({record['Rule_Violations']}):** {record['Violated_Rules_Text']}  \n"
            f"**Overall Result:** {record['Drug_Likeness_Result']}"
        )
    else:
        st.error(
            f"**Violated Rules ({record['Rule_Violations']}):** {record['Violated_Rules_Text']}  \n"
            f"**Overall Result:** {record['Drug_Likeness_Result']}"
        )


def _page_home(df: pd.DataFrame, dark_images: dict[str, bytes]) -> None:
    hex_svg = _load_svg("logo.svg")
    st.markdown(
        f"""
        <div class="ds-mol-canvas">
            <div class="ds-mol-orb orb-a"></div>
            <div class="ds-mol-orb orb-b"></div>
            <div class="ds-hex-float">{hex_svg}</div>
            <span class="ds-pill">COMPUTATIONAL CHEMINFORMATICS</span>
            <span class="ds-pill">RDKIT ENGINE</span>
            <span class="ds-pill">LIPINSKI RULE OF FIVE</span>
            <h1 style="font-size:2.45rem; margin:0.4rem 0 0.6rem 0;">
                DRUGSCAPE <span style="color:#00E5FF;">– Drug-Likeness Analyzer</span>
            </h1>
            <p style="font-size:1.05rem; color:#C4B5FD; max-width:780px; line-height:1.65;">
                A live RDKit computational drug-discovery platform analyzing ten clinically approved
                medicines from verified canonical SMILES strings against Lipinski's Rule of Five,
                delivering interactive chemical space visualizations, custom SMILES screening, and
                exportable research reports.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    total = len(df)
    passed = int((df["Lipinski_Status"] == "PASS").sum())
    failed = total - passed
    avg_mw = float(df["Molecular_Weight"].mean())
    avg_qed = float(df["QED"].mean())

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(_kpi_card("Analyzed Medicines", str(total), "Real-time RDKit evaluation"), unsafe_allow_html=True)
    c2.markdown(_kpi_card("Lipinski Parameters", "4 Rules", "MW, LogP, HBD & HBA thresholds"), unsafe_allow_html=True)
    c3.markdown(
        _kpi_card("Lipinski PASS / FAIL", f"{passed} / {failed}", f"{passed / total * 100:.0f}% oral compliance rate"),
        unsafe_allow_html=True,
    )
    c4.markdown(_kpi_card("Mean MW & QED", f"{avg_mw:.1f} Da", f"Mean drug-likeness QED: {avg_qed:.3f}"), unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)
    col_left, col_right = st.columns([1.2, 1])

    with col_left:
        st.markdown(
            """
            <div class="ds-card">
                <h3 style="margin-top:0;">Project Objective & Scientific Scope</h3>
                <p style="color:#CBD5E1; line-height:1.65;">
                    Early-stage drug discovery requires filtering candidate compounds for oral bioavailability
                    prior to costly synthesis and biological assays. <b>DRUGSCAPE</b> automates this triage
                    using <b>RDKit</b> to parse canonical SMILES, compute molecular weight, Wildman-Crippen LogP,
                    hydrogen bond donors/acceptors, TPSA, and QED, and benchmark ten benchmark pharmaceuticals
                    against Christopher Lipinski's Rule of Five.
                </p>
                <div style="margin-top:0.8rem;">
                    <span class="ds-pill">MW ≤ 500 Da</span>
                    <span class="ds-pill">LogP ≤ 5</span>
                    <span class="ds-pill">HBD ≤ 5</span>
                    <span class="ds-pill">HBA ≤ 10</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(plot_pass_fail_donut(df), width="stretch")

    with col_right:
        st.markdown("### 🔬 Featured Compound Snapshots")
        preview_names = ["Paracetamol", "Atorvastatin", "Caffeine", "Amoxicillin"]
        grid_cols = st.columns(2)
        for idx, name in enumerate(preview_names):
            row = df[df["Medicine_Name"] == name].iloc[0]
            with grid_cols[idx % 2]:
                st.markdown('<div class="ds-mol-frame">', unsafe_allow_html=True)
                st.image(dark_images[name], width="stretch")
                st.markdown(
                    f"<div style='font-weight:700; margin-top:0.25rem;'>{name}</div>"
                    f"<div style='font-size:0.78rem; color:#94A3B8; margin-bottom:0.35rem;'>"
                    f"MW {row['Molecular_Weight']:.1f} | LogP {row['LogP']:.2f}</div>"
                    f"{_status_badge(row['Lipinski_Status'])}",
                    unsafe_allow_html=True,
                )
                st.markdown("</div><br/>", unsafe_allow_html=True)


def _page_results_dashboard(df: pd.DataFrame) -> None:
    st.markdown("## 📊 Lipinski Results Dashboard & Medicine Database")
    st.caption("All physicochemical properties below are computed directly from canonical SMILES using RDKit.")

    f1, f2, f3 = st.columns([1.4, 1, 1])
    search_q = f1.text_input("Search medicine, class, or SMILES", placeholder="e.g., Atorvastatin, NSAID...")
    status_filter = f2.selectbox("Filter by Status", ["All", "PASS", "FAIL"])
    sort_by = f3.selectbox("Sort by", ["Medicine_ID", "Molecular_Weight", "LogP", "HBD", "HBA", "Rule_Violations", "QED"])

    filtered = df.copy()
    if search_q.strip():
        q = search_q.strip().lower()
        mask = (
            filtered["Medicine_Name"].str.lower().str.contains(q)
            | filtered["Therapeutic_Class"].str.lower().str.contains(q)
            | filtered["Canonical_SMILES"].str.lower().str.contains(q)
        )
        filtered = filtered[mask]
    if status_filter != "All":
        filtered = filtered[filtered["Lipinski_Status"] == status_filter]
    filtered = filtered.sort_values(sort_by, ascending=True)

    display_cols = [
        "Medicine_Name",
        "Therapeutic_Class",
        "Molecular_Formula",
        "Molecular_Weight",
        "LogP",
        "HBD",
        "HBA",
        "Rule_Violations",
        "Violated_Rules_Text",
        "Lipinski_Status",
    ]
    table_df = filtered[display_cols].rename(
        columns={
            "Medicine_Name": "Medicine Name",
            "Therapeutic_Class": "Class",
            "Molecular_Formula": "Formula",
            "Molecular_Weight": "MW (Da)",
            "Rule_Violations": "Violations",
            "Violated_Rules_Text": "Violated Rules",
            "Lipinski_Status": "Final Status",
        }
    )

    def _style_status(val: str) -> str:
        if val == "PASS":
            return "background-color: rgba(16, 185, 129, 0.25); color: #6EE7B7; font-weight: 700;"
        return "background-color: rgba(239, 68, 68, 0.28); color: #FCA5A5; font-weight: 700;"

    styled = table_df.style.map(_style_status, subset=["Final Status"]).format({"MW (Da)": "{:.2f}", "LogP": "{:.2f}"})
    st.dataframe(styled, width="stretch", hide_index=True, height=405)

    st.markdown("### 🔎 Detailed Lipinski Rule Inspector")
    if filtered.empty:
        st.info("No medicines match the active filter criteria.")
        return

    selected_med = st.selectbox("Inspect individual Lipinski rule checks for:", filtered["Medicine_Name"].tolist())
    rec = filtered[filtered["Medicine_Name"] == selected_med].iloc[0].to_dict()
    _render_rule_breakdown(rec)


def _page_molecular_viz(df: pd.DataFrame, dark_images: dict[str, bytes]) -> None:
    st.markdown("## 🧪 2D Molecular Visualization & Compound Comparator")

    tab_single, tab_compare = st.tabs(["Single Compound Explorer", "Side-by-Side Medicine Comparison"])

    with tab_single:
        med_name = st.selectbox("Select Medicine", df["Medicine_Name"].tolist(), key="single_mol_select")
        row = df[df["Medicine_Name"] == med_name].iloc[0].to_dict()

        left, right = st.columns([1.05, 1.25])
        with left:
            st.markdown('<div class="ds-mol-frame">', unsafe_allow_html=True)
            st.image(dark_images[med_name], caption=f"RDKit 2D Structure — {med_name}", width="stretch")
            st.markdown("</div>", unsafe_allow_html=True)
            st.download_button(
                label=f"⬇️ Download {med_name} Structure (PNG)",
                data=dark_images[med_name],
                file_name=f"{med_name.lower().replace(' ', '_')}_structure.png",
                mime="image/png",
                width="stretch",
            )

        with right:
            st.markdown(
                f"""
                <div class="ds-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <h3 style="margin:0;">{med_name}</h3>
                        {_status_badge(row['Lipinski_Status'])}
                    </div>
                    <p style="color:#C4B5FD; margin:0.35rem 0 0.8rem 0;">
                        <b>{row['Therapeutic_Class']}</b> • Route: {row['Administration_Route']}
                    </p>
                    <p style="color:#CBD5E1; font-size:0.93rem;"><b>Indication:</b> {row['Primary_Indication']}</p>
                    <p style="color:#CBD5E1; font-size:0.93rem;"><b>Mechanism:</b> {row['Mechanism_Summary']}</p>
                    <p style="color:#94A3B8; font-size:0.86rem;">
                        <b>Formula:</b> {row['Molecular_Formula']} |
                        <b>TPSA:</b> {row['TPSA']:.2f} Å² |
                        <b>Rotatable Bonds:</b> {row['Rotatable_Bonds']} |
                        <b>Aromatic Rings:</b> {row['Aromatic_Rings']} |
                        <b>QED:</b> {row['QED']:.3f}
                    </p>
                    <div style="font-size:0.8rem; color:#00E5FF; margin-top:0.4rem;">Canonical SMILES</div>
                    <code style="word-break:break-all; color:#F8FAFC;">{row['Canonical_SMILES']}</code>
                </div>
                """,
                unsafe_allow_html=True,
            )
            _render_rule_breakdown(row)

    with tab_compare:
        selected_list = st.multiselect(
            "Select 2 to 4 medicines to compare side by side",
            df["Medicine_Name"].tolist(),
            default=["Paracetamol", "Atorvastatin", "Amoxicillin"],
            max_selections=4,
        )
        if len(selected_list) < 2:
            st.info("Select at least 2 medicines to render side-by-side structures and radar comparison.")
            return

        comp_cols = st.columns(len(selected_list))
        for col, name in zip(comp_cols, selected_list):
            rec = df[df["Medicine_Name"] == name].iloc[0]
            with col:
                st.markdown('<div class="ds-mol-frame">', unsafe_allow_html=True)
                st.image(dark_images[name], width="stretch")
                st.markdown(
                    f"**{name}**  \n"
                    f"MW: `{rec['Molecular_Weight']:.1f}` Da | LogP: `{rec['LogP']:.2f}`  \n"
                    f"HBD: `{rec['HBD']}` | HBA: `{rec['HBA']}` | QED: `{rec['QED']:.3f}`",
                )
                st.markdown(_status_badge(rec["Lipinski_Status"]), unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)

        st.plotly_chart(plot_lipinski_radar(df, selected_list), width="stretch")


def _page_data_viz(df: pd.DataFrame) -> None:
    st.markdown("## 📈 Interactive Drug-Likeness Data Visualizations")

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(plot_mw_comparison(df), width="stretch")
    with c2:
        st.plotly_chart(plot_logp_comparison(df), width="stretch")

    c3, c4 = st.columns([1.35, 1])
    with c3:
        st.plotly_chart(plot_hbd_hba_comparison(df), width="stretch")
    with c4:
        st.plotly_chart(plot_pass_fail_donut(df), width="stretch")

    st.plotly_chart(plot_chemical_space_scatter(df), width="stretch")

    with st.expander("View Publication-Grade Matplotlib Summary Figure"):
        with st.spinner("Rendering high-DPI Matplotlib summary..."):
            png_bytes = generate_matplotlib_summary_png(df)
        st.image(png_bytes, width="stretch")
        st.download_button(
            "⬇️ Download Summary Chart (PNG)",
            data=png_bytes,
            file_name="drugscape_summary_charts.png",
            mime="image/png",
        )


def _page_custom_analyzer(strict_mode: bool) -> None:
    st.markdown("## 🧬 Custom Molecule SMILES Analyzer")
    st.caption("Paste any SMILES string to validate structure, canonicalize, depict 2D geometry, and check Lipinski compliance.")

    if "custom_name" not in st.session_state:
        st.session_state["custom_name"] = "Dopamine"
    if "custom_smiles" not in st.session_state:
        st.session_state["custom_smiles"] = "NCCc1ccc(O)c(O)c1"

    st.markdown("**Quick-Load Example Molecules:**")
    ex_cols = st.columns(len(CUSTOM_EXAMPLES))
    for col, (label, payload) in zip(ex_cols, CUSTOM_EXAMPLES.items()):
        if col.button(label.split(" (")[0], width="stretch"):
            st.session_state["custom_name"] = payload["name"]
            st.session_state["custom_smiles"] = payload["smiles"]

    with st.form("custom_smiles_form"):
        c_name = st.text_input("Molecule Name", key="custom_name")
        c_smiles = st.text_area("SMILES String", key="custom_smiles", height=90, help="Enter valid SMILES notation.")
        submitted = st.form_submit_button("🔬 Analyze Molecule with RDKit")

    if submitted or st.session_state.get("custom_smiles"):
        try:
            with st.spinner("Running RDKit molecular parsing and Lipinski evaluation..."):
                result = analyze_smiles(c_smiles, name=c_name, strict_mode=strict_mode)
                mol_png = render_molecule_png(result["Canonical_SMILES"], size=(580, 400), dark_bg=True)

            st.success(f"Valid molecule parsed: **{result['Medicine_Name']}** ({result['Molecular_Formula']})")
            left, right = st.columns([1, 1.35])
            with left:
                st.markdown('<div class="ds-mol-frame">', unsafe_allow_html=True)
                st.image(mol_png, caption=f"RDKit 2D Depiction — {result['Medicine_Name']}", width="stretch")
                st.markdown("</div>", unsafe_allow_html=True)
                st.download_button(
                    "⬇️ Download Structure PNG",
                    data=mol_png,
                    file_name=f"{result['Medicine_Name'].lower().replace(' ', '_')}_custom.png",
                    mime="image/png",
                    width="stretch",
                )

            with right:
                st.markdown(
                    f"""
                    <div class="ds-card">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <h3 style="margin:0;">{result['Medicine_Name']}</h3>
                            {_status_badge(result['Lipinski_Status'])}
                        </div>
                        <p style="color:#94A3B8; margin:0.5rem 0;">
                            <b>Formula:</b> {result['Molecular_Formula']} |
                            <b>TPSA:</b> {result['TPSA']:.2f} Å² |
                            <b>Rotatable Bonds:</b> {result['Rotatable_Bonds']} |
                            <b>QED:</b> {result['QED']:.3f}
                        </p>
                        <div style="font-size:0.8rem; color:#00E5FF;">Canonical SMILES</div>
                        <code style="word-break:break-all;">{result['Canonical_SMILES']}</code>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                _render_rule_breakdown(result)

            custom_df = pd.DataFrame(
                [
                    {
                        k: result[k]
                        for k in [
                            "Medicine_Name",
                            "Molecular_Formula",
                            "Canonical_SMILES",
                            "Molecular_Weight",
                            "LogP",
                            "HBD",
                            "HBA",
                            "TPSA",
                            "QED",
                            "Rule_Violations",
                            "Violated_Rules_Text",
                            "Lipinski_Status",
                        ]
                    }
                ]
            )
            st.download_button(
                "⬇️ Download Custom Result (CSV)",
                data=custom_df.to_csv(index=False).encode("utf-8"),
                file_name="custom_molecule_analysis.csv",
                mime="text/csv",
            )
        except ValueError as err:
            st.error(f"**SMILES Validation Error:** {err}")
        except Exception as err:  # pragma: no cover
            st.error(f"**Unexpected Analysis Error:** {err}")


def _page_downloads(
    df: pd.DataFrame,
    dark_images: dict[str, bytes],
    light_images: dict[str, bytes],
) -> None:
    st.markdown("## 📥 Downloads, Research Reports & Analysis Summary")

    export_df = df.drop(columns=["Violated_Rules", "Rule_Status"], errors="ignore")
    csv_bytes = export_df.to_csv(index=False).encode("utf-8")
    zip_bytes = generate_images_zip(dark_images)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    export_df.to_csv(REPORTS_DIR / "drugscape_lipinski_results.csv", index=False)

    with st.spinner("Generating PDF research report with embedded RDKit structures and charts..."):
        chart_png = generate_matplotlib_summary_png(df)
        pdf_bytes = generate_pdf_report(
            df=df,
            summary_chart_png=chart_png,
            light_mol_images=light_images,
            out_path=REPORTS_DIR / "DRUGSCAPE_Lipinski_Report.pdf",
        )

    st.success("All downloadable artifacts (CSV, PDF Research Report, and 10 PNG Molecular Drawings) are ready.")

    d1, d2, d3 = st.columns(3)
    with d1:
        st.markdown(
            '<div class="ds-card"><h4>📄 CSV Dataset Results</h4>'
            '<p style="color:#94A3B8; font-size:0.88rem;">Complete RDKit descriptor & Lipinski compliance table for all 10 medicines.</p></div>',
            unsafe_allow_html=True,
        )
        st.download_button(
            "⬇️ Download CSV Results",
            data=csv_bytes,
            file_name="drugscape_lipinski_results.csv",
            mime="text/csv",
            width="stretch",
        )
    with d2:
        st.markdown(
            '<div class="ds-card"><h4>📑 PDF Research Report</h4>'
            '<p style="color:#94A3B8; font-size:0.88rem;">Multi-page ReportLab scientific report with summary table, charts & 2D structures.</p></div>',
            unsafe_allow_html=True,
        )
        st.download_button(
            "⬇️ Download PDF Report",
            data=pdf_bytes,
            file_name="DRUGSCAPE_Lipinski_Report.pdf",
            mime="application/pdf",
            width="stretch",
        )
    with d3:
        st.markdown(
            '<div class="ds-card"><h4>🖼️ Molecular Structures (ZIP)</h4>'
            '<p style="color:#94A3B8; font-size:0.88rem;">High-resolution RDKit 2D PNG images for all 10 benchmark medicines.</p></div>',
            unsafe_allow_html=True,
        )
        st.download_button(
            "⬇️ Download All PNGs (ZIP)",
            data=zip_bytes,
            file_name="drugscape_molecular_structures.zip",
            mime="application/zip",
            width="stretch",
        )

    st.markdown("### 📝 Complete Analysis Summary")
    passed_names = df[df["Lipinski_Status"] == "PASS"]["Medicine_Name"].tolist()
    failed_df = df[df["Lipinski_Status"] == "FAIL"]
    failed_summary = (
        ", ".join(f"{r['Medicine_Name']} ({r['Violated_Rules_Text']})" for _, r in failed_df.iterrows())
        if not failed_df.empty
        else "None"
    )
    st.markdown(
        f"""
        <div class="ds-card">
            <ul>
                <li><b>Total Medicines Evaluated:</b> {len(df)} clinically approved drugs</li>
                <li><b>Compliant Compounds ({len(passed_names)}):</b> {', '.join(passed_names)}</li>
                <li><b>Non-Compliant Compounds ({len(failed_df)}):</b> {failed_summary}</li>
                <li><b>Molecular Weight Range:</b> {df['Molecular_Weight'].min():.2f} Da ({df.loc[df['Molecular_Weight'].idxmin(), 'Medicine_Name']})
                    to {df['Molecular_Weight'].max():.2f} Da ({df.loc[df['Molecular_Weight'].idxmax(), 'Medicine_Name']})</li>
                <li><b>LogP Range:</b> {df['LogP'].min():.2f} ({df.loc[df['LogP'].idxmin(), 'Medicine_Name']})
                    to {df['LogP'].max():.2f} ({df.loc[df['LogP'].idxmax(), 'Medicine_Name']})</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _page_education() -> None:
    st.markdown("## 🎓 Computational Medicinal Chemistry Guide")
    st.caption("Core concepts behind DRUGSCAPE, RDKit descriptors, and Lipinski's Rule of Five.")

    for topic in EDUCATIONAL_TOPICS:
        with st.expander(f"{topic['title']} — {topic['badge']}", expanded=topic["title"].startswith(("1.", "7.", "8."))):
            st.markdown(f"**Summary:** {topic['summary']}")
            st.markdown(topic["body"])


def _page_about() -> None:
    st.markdown("## ℹ️ About DRUGSCAPE")

    st.markdown(
        """
        <div class="ds-card">
            <h3>Project Objective</h3>
            <p style="color:#CBD5E1; line-height:1.65;">
                DRUGSCAPE is a computational drug discovery web platform engineered to demonstrate
                end-to-end cheminformatics evaluation of ten widely prescribed medicines using
                <b>RDKit</b> and <b>Lipinski's Rule of Five</b>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            """
            <div class="ds-card">
                <h4>Methodology & Workflow</h4>
                <ol style="color:#CBD5E1; line-height:1.7;">
                    <li><b>Dataset Ingestion:</b> Load verified canonical SMILES from <code>medicines.csv</code>.</li>
                    <li><b>Graph Parsing:</b> Construct RDKit <code>Mol</code> objects and enforce canonical SMILES.</li>
                    <li><b>Descriptor Calculation:</b> Compute MW, Wildman-Crippen LogP, HBD, HBA, TPSA & QED.</li>
                    <li><b>Rule-of-Five Audit:</b> Evaluate thresholds, count violations, and assign PASS/FAIL.</li>
                    <li><b>2D Rendering & Visualization:</b> Depict structures via Cairo/Pillow and chart chemical space.</li>
                    <li><b>Reporting:</b> Export live CSV datasets, PNG structure packs, and multi-page PDF reports.</li>
                </ol>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        stack_html = "".join(
            f"<li><b>{name}:</b> <span style='color:#CBD5E1;'>{desc}</span></li>" for name, desc in TECH_STACK
        )
        st.markdown(
            f"""
            <div class="ds-card">
                <h4>Technology Stack</h4>
                <ul style="line-height:1.7;">{stack_html}</ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="ds-card">
            <h4>Scientific Conclusion</h4>
            <p style="color:#CBD5E1; line-height:1.65;">
                Lipinski's Rule of Five remains a fast, transparent baseline filter for oral small-molecule
                drug-likeness. While 9 of the 10 benchmark medicines comply completely with all four thresholds,
                <b>Atorvastatin</b> illustrates how blockbuster therapeutics can exceed standard MW and LogP bounds
                yet succeed clinically via active hepatic uptake (OATP1B1) and modern salt formulation.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    _inject_theme()

    with st.sidebar:
        logo_svg = _load_svg("logo.svg")
        if logo_svg:
            st.markdown(f"<div style='text-align:center; margin-bottom:0.4rem;'>{logo_svg}</div>", unsafe_allow_html=True)
        st.markdown(
            "<div style='text-align:center; font-family:Space Grotesk,sans-serif; font-size:1.35rem; "
            "font-weight:700; color:#F8FAFC;'>DRUGSCAPE</div>"
            "<div style='text-align:center; font-size:0.78rem; color:#00E5FF; margin-bottom:1rem;'>"
            "RDKit Drug-Likeness Platform</div>",
            unsafe_allow_html=True,
        )

        page = st.radio(
            "Navigation",
            [
                "🏠 Home Dashboard",
                "📊 Results Dashboard",
                "🧪 Molecular Visualization",
                "📈 Data Visualization",
                "🧬 Custom Molecule Analyzer",
                "📥 Downloads & Reports",
                "🎓 Educational Hub",
                "ℹ️ About Project",
            ],
        )

        st.divider()
        strict_mode = st.toggle(
            "Strict 4/4 Lipinski Mode",
            value=False,
            help="Off: Classic Lipinski Ro5 (≤1 violation = PASS). On: Strict mode (0 violations required).",
        )

    if not RDKIT_AVAILABLE:
        st.error(
            "**RDKit could not be loaded in this Python environment.**  \n"
            f"Details: `{RDKIT_IMPORT_ERROR}`  \n\n"
            "Ensure `rdkit` is installed and permitted in your runtime environment (or deploy on Streamlit Community Cloud / Linux)."
        )
        return

    with st.spinner("Computing RDKit molecular descriptors for the 10-medicine database..."):
        df = _cached_analysis(strict_mode=strict_mode)
        records = df[["Medicine_Name", "Canonical_SMILES"]].to_dict("records")
        dark_images = _cached_dark_images(records)
        light_images = _cached_light_images(records)

    with st.sidebar:
        passed = int((df["Lipinski_Status"] == "PASS").sum())
        st.markdown(
            f"""
            <div class="ds-card" style="padding:0.85rem; margin-top:0.5rem;">
                <div style="font-size:0.75rem; color:#C4B5FD; font-weight:600;">LIVE ANALYSIS STATUS</div>
                <div style="font-size:0.95rem; margin-top:0.3rem;">
                    <b>{len(df)}</b> Medicines Analyzed<br/>
                    <span style="color:#10B981;"><b>{passed} PASS</b></span> •
                    <span style="color:#EF4444;"><b>{len(df) - passed} FAIL</b></span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if page == "🏠 Home Dashboard":
        _page_home(df, dark_images)
    elif page == "📊 Results Dashboard":
        _page_results_dashboard(df)
    elif page == "🧪 Molecular Visualization":
        _page_molecular_viz(df, dark_images)
    elif page == "📈 Data Visualization":
        _page_data_viz(df)
    elif page == "🧬 Custom Molecule Analyzer":
        _page_custom_analyzer(strict_mode)
    elif page == "📥 Downloads & Reports":
        _page_downloads(df, dark_images, light_images)
    elif page == "🎓 Educational Hub":
        _page_education()
    elif page == "ℹ️ About Project":
        _page_about()


if __name__ == "__main__":
    main()
