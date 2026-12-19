# DRUGSCAPE – Drug-Likeness Analyzer with RDKit

**DRUGSCAPE** is a computational drug discovery web application built with **Python**, **Streamlit**, and **RDKit**. It evaluates ten clinically approved medicines from verified canonical SMILES strings against **Lipinski's Rule of Five**, generates 2D molecular depictions, renders interactive chemical space visualizations, screens custom SMILES inputs, and exports CSV, PNG, and multi-page PDF research reports.

---

## Key Features

- **Home Dashboard:** Animated Midnight Violet + Electric Cyan glassmorphism UI with live KPI metrics and compound previews.
- **Medicine Database (`medicines.csv`):** Ten real-world drugs (*Paracetamol, Ibuprofen, Metformin, Atorvastatin, Aspirin, Caffeine, Amoxicillin, Omeprazole, Naproxen, Diclofenac*) with verified canonical SMILES and pharmacological metadata.
- **Live RDKit Molecular Analysis:** Computes Molecular Weight (MW), Wildman–Crippen LogP, Hydrogen Bond Donors (HBD), Hydrogen Bond Acceptors (HBA), TPSA, Rotatable Bonds, Aromatic Rings, QED, and molecular formulas at runtime.
- **Lipinski Rule of Five Evaluation:** Checks `MW ≤ 500 Da`, `LogP ≤ 5`, `HBD ≤ 5`, and `HBA ≤ 10`, highlights violated rules, and supports both classic (`≤ 1` violation) and strict (`0` violations) modes.
- **Interactive Results & Visuals:** Filterable PASS/FAIL comparison table, side-by-side 2D compound comparator, Plotly bar/donut/scatter/radar charts, and high-DPI Matplotlib summary plots.
- **Custom SMILES Analyzer:** Real-time SMILES validation with clear error handling, preset example molecules, 2D structure rendering, and CSV/PNG downloads.
- **Downloadable Research Artifacts:** One-click CSV dataset export, ZIP bundle of all RDKit 2D PNG structures, and a multi-page ReportLab PDF research report.
- **Educational Hub & About Page:** Explains drug-likeness, RDKit, SMILES, physicochemical descriptors, Lipinski's Rule of Five, and why successful drugs can violate Ro5.

---

## Project Structure

```text
DRUGSCAPE/
├── app.py                   # Main Streamlit multipage application
├── generate_assets.py       # Optional CLI script to pre-generate PNGs & PDF reports
├── medicines.csv            # 10 real medicines with verified canonical SMILES
├── requirements.txt         # Python dependencies
├── README.md                # Documentation & deployment guide
├── .gitignore               # Git ignore rules
├── .streamlit/
│   └── config.toml          # Midnight Violet + Electric Cyan Streamlit theme
├── assets/
│   ├── custom.css           # Glassmorphism, animations & responsive styling
│   ├── logo.svg             # DRUGSCAPE hexagonal molecular emblem
│   └── molecular_bg.svg     # Decorative molecular vector graphic
├── drugscape/
│   ├── __init__.py          # Package exports
│   ├── analyzer.py          # RDKit descriptor calculation, Lipinski audit & 2D drawing
│   ├── charts.py            # Plotly & Matplotlib charts
│   ├── content.py           # Educational guide & project overview content
│   └── reports.py           # ReportLab PDF report & ZIP image pack generators
├── molecular_images/        # Auto-populated 2D molecular PNG structures
└── reports/                 # Auto-populated CSV & PDF research reports
```

---

## Local Setup & Execution

1. **Clone the repository**
   ```bash
   git clone https://github.com/tharanip905-sketch/Drug-RDKit-.git
   cd Drug-RDKit-
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. *(Optional)* Pre-generate `molecular_images/` and `reports/` via CLI:
   ```bash
   python generate_assets.py
   ```

5. **Run the application**
   ```bash
   streamlit run app.py
   ```

---

## Deploying to Streamlit Community Cloud

1. Push this repository to GitHub (`tharanip905-sketch/Drug-RDKit-`).
2. Go to [share.streamlit.io](https://share.streamlit.io) and click **New app**.
3. Select repository `tharanip905-sketch/Drug-RDKit-`, branch `main`, and main file path `app.py`.
4. Click **Deploy** — Streamlit Cloud will automatically install `requirements.txt` (including `rdkit`) and launch `DRUGSCAPE`.

---

## Technology Stack

- **Python**
- **Streamlit**
- **RDKit**
- **Pandas & NumPy**
- **Plotly & Matplotlib**
- **ReportLab & Pillow**
