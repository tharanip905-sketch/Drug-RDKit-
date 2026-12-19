"""Educational modules, preset custom molecules, and About Project content."""

from __future__ import annotations

CUSTOM_EXAMPLES: dict[str, dict[str, str]] = {
    "Dopamine (Neurotransmitter)": {
        "name": "Dopamine",
        "smiles": "NCCc1ccc(O)c(O)c1",
    },
    "Tamoxifen (Lipophilic Oncology Drug)": {
        "name": "Tamoxifen",
        "smiles": "CC/C(=C(\\c1ccccc1)/c1ccc(OCCN(C)C)cc1)c1ccccc1",
    },
    "Erythromycin (Beyond-Ro5 Macrolide)": {
        "name": "Erythromycin",
        "smiles": "CC[C@H]1OC(=O)[C@H](C)[C@@H](O[C@H]2C[C@@](C)(OC)[C@@H](O)[C@H](C)O2)[C@H](C)[C@@H](O[C@@H]2O[C@H](C)C[C@@H](N(C)C)[C@H]2O)[C@](C)(O)C[C@@H](C)C(=O)[C@H](C)[C@@H](O)[C@]1(C)O",
    },
    "Glucose (Highly Polar Nutrient)": {
        "name": "D-Glucose",
        "smiles": "OC[C@H]1OC(O)[C@H](O)[C@@H](O)[C@@H]1O",
    },
}

EDUCATIONAL_TOPICS: list[dict[str, str]] = [
    {
        "title": "1. What is Drug-Likeness?",
        "badge": "Pharmacokinetics & ADME",
        "summary": "A qualitative measure of how closely a candidate molecule's physicochemical properties resemble successful oral drugs.",
        "body": (
            "Drug-likeness estimates the probability that a small molecule will achieve adequate "
            "aqueous solubility, intestinal permeability, metabolic stability, and oral bioavailability. "
            "Filtering out poorly drug-like structures early in computational screening prevents costly "
            "late-stage preclinical and clinical failures."
        ),
    },
    {
        "title": "2. What is RDKit?",
        "badge": "Open-Source Cheminformatics",
        "summary": "An industry-standard C++/Python toolkit for molecular representation, descriptor calculation, and 2D/3D structure rendering.",
        "body": (
            "RDKit parses chemical line notations (such as SMILES and SDF), builds molecular graphs "
            "of atoms and bonds, canonicalizes structures, computes hundreds of physicochemical descriptors "
            "(MW, Wildman-Crippen LogP, HBD, HBA, TPSA, QED), and renders publication-quality 2D depictions."
        ),
    },
    {
        "title": "3. What is SMILES?",
        "badge": "Molecular Representation",
        "summary": "Simplified Molecular-Input Line-Entry System — an ASCII string encoding molecular graphs.",
        "body": (
            "SMILES represents atoms with element symbols (`C`, `N`, `O`, `S`, `Cl`), bonds (`=`, `#`), "
            "branches with parentheses `(...)`, and ring closures with matching digits (`c1ccccc1` for benzene). "
            "Canonical SMILES algorithms guarantee one unique, reproducible string per chemical structure."
        ),
    },
    {
        "title": "4. What is Molecular Weight (MW)?",
        "badge": "Lipinski Limit ≤ 500 Da",
        "summary": "The sum of atomic weights of all atoms in a molecule, measured in Daltons (Da or g/mol).",
        "body": (
            "Smaller molecules diffuse more readily across lipid bilayers and paracellular gaps. "
            "As MW rises above 500 Da, passive membrane permeability drops sharply and hepatic clearance "
            "or poor dissolution becomes far more likely."
        ),
    },
    {
        "title": "5. What is LogP?",
        "badge": "Lipinski Limit ≤ 5",
        "summary": "The base-10 logarithm of the octanol–water partition coefficient, measuring lipophilicity.",
        "body": (
            "LogP = log10([Solute]octanol / [Solute]water). A balanced LogP (typically 1 to 3) lets a drug "
            "dissolve in aqueous GI fluids while still crossing fatty cell membranes. Values > 5 indicate "
            "excessive hydrophobicity, leading to poor solubility, high plasma protein binding, and off-target toxicity."
        ),
    },
    {
        "title": "6. Hydrogen Bond Donors (HBD) & Acceptors (HBA)",
        "badge": "Limits: HBD ≤ 5 | HBA ≤ 10",
        "summary": "Counts of polar O–H / N–H donor groups and electronegative N / O acceptor atoms.",
        "body": (
            "Excessive hydrogen-bonding groups force a molecule to hold tightly onto its surrounding shell "
            "of water molecules. Stripping off that hydration shell to cross a hydrophobic cell membrane carries "
            "a high energetic penalty, reducing passive oral absorption."
        ),
    },
    {
        "title": "7. What is Lipinski's Rule of Five?",
        "badge": "Christopher A. Lipinski (1997)",
        "summary": "A landmark heuristic stating that orally active drugs typically violate no more than one of four thresholds.",
        "body": (
            "Formulated after analyzing thousands of clinical drug candidates at Pfizer, the rule checks four "
            "thresholds whose limits are all multiples of 5: MW ≤ 500 Da, LogP ≤ 5, HBD ≤ 5, and HBA ≤ 10. "
            "Compounds violating two or more criteria are flagged for elevated oral absorption risk."
        ),
    },
    {
        "title": "8. Why Can Successful Medicines Violate Lipinski's Rules?",
        "badge": "Beyond Rule of 5 (bRo5)",
        "summary": "Real-world therapies like Atorvastatin, Macrolides, and Biologics succeed through specialized mechanisms.",
        "body": (
            "Lipinski's guidelines apply primarily to **passive diffusion** of small oral molecules. "
            "Successful medicines can violate the rules when they:\n"
            "- **Use active transport:** Influx transporters (e.g., OATP1B1 for Atorvastatin) actively ferry drugs across membranes.\n"
            "- **Originate from natural products:** Antibiotics like Erythromycin and Vancomycin evolved macrocyclic conformations that shield polar groups.\n"
            "- **Use non-oral delivery:** Intravenous, inhaled, or subcutaneous routes bypass intestinal absorption barriers.\n"
            "- **Employ prodrugs or advanced formulations:** Amorphous solid dispersions and salt forms (e.g., Atorvastatin calcium) overcome low solubility."
        ),
    },
]

TECH_STACK: list[tuple[str, str]] = [
    ("Python 3", "Core runtime & scientific orchestration"),
    ("RDKit", "SMILES parsing, canonicalization, Lipinski descriptors, QED & 2D PNG drawing"),
    ("Streamlit", "Interactive multipage research dashboard & downloads"),
    ("Pandas & NumPy", "Tabular dataset management & numerical aggregation"),
    ("Plotly", "Interactive hover charts, chemical space scatter & normalized radar plots"),
    ("Matplotlib", "High-DPI multi-panel summary figures for publication & PDF reports"),
    ("ReportLab & Pillow", "Automated multi-page PDF research report generation with embedded structures"),
]
