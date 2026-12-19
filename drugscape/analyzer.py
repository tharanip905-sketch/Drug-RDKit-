"""RDKit molecular analysis and Lipinski Rule of Five evaluation engine."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
import re
from typing import Any

import pandas as pd
from PIL import Image
from rdkit import Chem
from rdkit.Chem import Descriptors, Draw, Lipinski, QED, rdDepictor, rdMolDescriptors

try:
    from rdkit.Chem.Draw import rdMolDraw2D
except ImportError:  # pragma: no cover
    rdMolDraw2D = None

# Data-driven definition of Lipinski's Rule of Five thresholds
LIPINSKI_RULES: list[dict[str, Any]] = [
    {
        "key": "Molecular_Weight",
        "label": "Molecular Weight (MW)",
        "threshold": 500.0,
        "unit": "Da",
        "rule_text": "MW ≤ 500 Da",
    },
    {
        "key": "LogP",
        "label": "Wildman-Crippen LogP",
        "threshold": 5.0,
        "unit": "",
        "rule_text": "LogP ≤ 5",
    },
    {
        "key": "HBD",
        "label": "Hydrogen Bond Donors (HBD)",
        "threshold": 5,
        "unit": "",
        "rule_text": "HBD ≤ 5",
    },
    {
        "key": "HBA",
        "label": "Hydrogen Bond Acceptors (HBA)",
        "threshold": 10,
        "unit": "",
        "rule_text": "HBA ≤ 10",
    },
]


def _slugify(value: str) -> str:
    """Create a filesystem-safe lowercase identifier."""
    return re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_") or "molecule"


def _evaluate_lipinski(metrics: dict[str, float | int], strict_mode: bool = False) -> dict[str, Any]:
    """Evaluate the 4 Lipinski Rule of Five conditions uniformly."""
    rule_status: dict[str, bool] = {}
    violated_rules: list[str] = []

    for rule in LIPINSKI_RULES:
        key = rule["key"]
        val = metrics[key]
        threshold = rule["threshold"]
        passed = val <= threshold
        rule_status[key] = passed
        if not passed:
            unit_suffix = f" {rule['unit']}" if rule["unit"] else ""
            violated_rules.append(f"{rule['rule_text']} (Actual: {val}{unit_suffix})")

    violations = len(violated_rules)
    max_allowed = 0 if strict_mode else 1
    overall_pass = violations <= max_allowed
    status = "PASS" if overall_pass else "FAIL"

    if violations == 0:
        summary = "Optimal Drug-Likeness — Satisfies all 4 Lipinski criteria (0 violations)."
    elif violations == 1 and not strict_mode:
        summary = (
            "Acceptable Oral Drug-Likeness — 1 violation permitted under Lipinski's "
            "Rule of Five (≤ 1 violation)."
        )
    elif violations == 1 and strict_mode:
        summary = "Borderline — Fails strict 4/4 compliance due to 1 Lipinski violation."
    else:
        summary = (
            f"Non-Compliant Oral Profile — {violations} Lipinski violations detected; "
            "low predicted passive oral permeability/solubility."
        )

    return {
        "Rule_Status": rule_status,
        "Violated_Rules": violated_rules,
        "Violated_Rules_Text": "; ".join(violated_rules) if violated_rules else "None",
        "Rule_Violations": violations,
        "Lipinski_Status": status,
        "Drug_Likeness_Result": summary,
    }


def analyze_smiles(
    smiles: str,
    name: str = "Custom Molecule",
    strict_mode: bool = False,
) -> dict[str, Any]:
    """Parse a SMILES string with RDKit and compute Lipinski & physicochemical descriptors.

    Raises:
        ValueError: If the SMILES string is empty or cannot be parsed into a valid molecule.
    """
    cleaned = (smiles or "").strip()
    if not cleaned:
        raise ValueError("Please enter a SMILES string before running analysis.")

    mol = Chem.MolFromSmiles(cleaned)
    if mol is None:
        raise ValueError(
            f"Invalid SMILES string: '{cleaned}'. Check atom symbols, ring closures, "
            "valence, and parentheses."
        )

    canonical_smiles = Chem.MolToSmiles(mol, canonical=True)
    metrics: dict[str, float | int] = {
        "Molecular_Weight": round(float(Descriptors.MolWt(mol)), 2),
        "LogP": round(float(Descriptors.MolLogP(mol)), 2),
        "HBD": int(Lipinski.NumHDonors(mol)),
        "HBA": int(Lipinski.NumHAcceptors(mol)),
    }

    lipinski = _evaluate_lipinski(metrics, strict_mode=strict_mode)

    return {
        "Medicine_Name": name.strip() or "Custom Molecule",
        "Input_SMILES": cleaned,
        "Canonical_SMILES": canonical_smiles,
        "Molecular_Formula": rdMolDescriptors.CalcMolFormula(mol),
        **metrics,
        "TPSA": round(float(Descriptors.TPSA(mol)), 2),
        "Rotatable_Bonds": int(Lipinski.NumRotatableBonds(mol)),
        "Aromatic_Rings": int(rdMolDescriptors.CalcNumAromaticRings(mol)),
        "Heavy_Atoms": int(mol.GetNumHeavyAtoms()),
        "QED": round(float(QED.qed(mol)), 3),
        **lipinski,
    }


def analyze_dataset(csv_path: str | Path, strict_mode: bool = False) -> pd.DataFrame:
    """Load the medicine CSV dataset and compute RDKit Lipinski descriptors for every entry."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found at: {path}")

    raw_df = pd.read_csv(path)
    required_cols = {"Medicine_Name", "Canonical_SMILES"}
    missing = required_cols - set(raw_df.columns)
    if missing:
        raise ValueError(f"Dataset missing required columns: {sorted(missing)}")

    records: list[dict[str, Any]] = []
    for _, row in raw_df.iterrows():
        analysis = analyze_smiles(
            smiles=str(row["Canonical_SMILES"]),
            name=str(row["Medicine_Name"]),
            strict_mode=strict_mode,
        )
        merged = {
            "Medicine_ID": row.get("Medicine_ID", ""),
            "Medicine_Name": analysis["Medicine_Name"],
            "Therapeutic_Class": row.get("Therapeutic_Class", "N/A"),
            "Primary_Indication": row.get("Primary_Indication", "N/A"),
            "Administration_Route": row.get("Administration_Route", "Oral"),
            "Mechanism_Summary": row.get("Mechanism_Summary", ""),
            "Molecular_Formula": analysis["Molecular_Formula"],
            "Canonical_SMILES": analysis["Canonical_SMILES"],
            "Molecular_Weight": analysis["Molecular_Weight"],
            "LogP": analysis["LogP"],
            "HBD": analysis["HBD"],
            "HBA": analysis["HBA"],
            "TPSA": analysis["TPSA"],
            "Rotatable_Bonds": analysis["Rotatable_Bonds"],
            "Aromatic_Rings": analysis["Aromatic_Rings"],
            "Heavy_Atoms": analysis["Heavy_Atoms"],
            "QED": analysis["QED"],
            "Rule_Violations": analysis["Rule_Violations"],
            "Violated_Rules": analysis["Violated_Rules"],
            "Violated_Rules_Text": analysis["Violated_Rules_Text"],
            "Rule_Status": analysis["Rule_Status"],
            "Lipinski_Status": analysis["Lipinski_Status"],
            "Drug_Likeness_Result": analysis["Drug_Likeness_Result"],
        }
        records.append(merged)

    return pd.DataFrame(records)


def render_molecule_png(
    smiles: str,
    size: tuple[int, int] = (540, 380),
    dark_bg: bool = True,
    out_path: str | Path | None = None,
) -> bytes:
    """Render a 2D chemical structure PNG using RDKit and optionally persist it."""
    mol = Chem.MolFromSmiles((smiles or "").strip())
    if mol is None:
        raise ValueError("Cannot render structure for invalid SMILES.")

    rdDepictor.Compute2DCoords(mol)
    width, height = size

    if rdMolDraw2D is not None:
        drawer = rdMolDraw2D.MolDraw2DCairo(width, height)
        opts = drawer.drawOptions()
        opts.bondLineWidth = 2.2
        opts.padding = 0.08
        if dark_bg:
            # Deep Navy background with crisp luminous atom colors
            opts.setBackgroundColour((13 / 255, 18 / 255, 41 / 255, 1.0))
            opts.setAtomPalette(
                {
                    0: (248 / 255, 250 / 255, 252 / 255),
                    6: (226 / 255, 232 / 255, 240 / 255),
                    7: (0 / 255, 229 / 255, 255 / 255),
                    8: (244 / 255, 114 / 255, 182 / 255),
                    9: (16 / 255, 185 / 255, 129 / 255),
                    15: (251 / 255, 191 / 255, 36 / 255),
                    16: (250 / 255, 204 / 255, 21 / 255),
                    17: (52 / 255, 211 / 255, 153 / 255),
                    35: (248 / 255, 113 / 255, 113 / 255),
                }
            )
        else:
            opts.setBackgroundColour((1.0, 1.0, 1.0, 1.0))
        drawer.DrawMolecule(mol)
        drawer.FinishDrawing()
        png_bytes = drawer.GetDrawingText()
    else:
        img: Image.Image = Draw.MolToImage(mol, size=(width, height))
        buf = BytesIO()
        img.save(buf, format="PNG")
        png_bytes = buf.getvalue()

    if out_path is not None:
        target = Path(out_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(png_bytes)

    return png_bytes


def ensure_molecule_images(
    df: pd.DataFrame,
    output_dir: str | Path,
    dark_bg: bool = True,
) -> dict[str, bytes]:
    """Generate and save 2D PNG molecular structures for all medicines in the dataset."""
    out_root = Path(output_dir)
    out_root.mkdir(parents=True, exist_ok=True)
    images: dict[str, bytes] = {}

    for _, row in df.iterrows():
        name = str(row["Medicine_Name"])
        smiles = str(row["Canonical_SMILES"])
        filename = f"{_slugify(name)}.png"
        png_bytes = render_molecule_png(
            smiles=smiles,
            size=(560, 400),
            dark_bg=dark_bg,
            out_path=out_root / filename,
        )
        images[name] = png_bytes

    return images
