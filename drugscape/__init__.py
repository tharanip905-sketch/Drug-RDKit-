"""DRUGSCAPE – Computational Drug-Likeness Analyzer powered by RDKit."""

from __future__ import annotations

from importlib import import_module
from typing import Any

_EXPORTS: dict[str, tuple[str, str]] = {
    "LIPINSKI_RULES": ("drugscape.analyzer", "LIPINSKI_RULES"),
    "analyze_dataset": ("drugscape.analyzer", "analyze_dataset"),
    "analyze_smiles": ("drugscape.analyzer", "analyze_smiles"),
    "ensure_molecule_images": ("drugscape.analyzer", "ensure_molecule_images"),
    "render_molecule_png": ("drugscape.analyzer", "render_molecule_png"),
    "generate_matplotlib_summary_png": ("drugscape.charts", "generate_matplotlib_summary_png"),
    "plot_chemical_space_scatter": ("drugscape.charts", "plot_chemical_space_scatter"),
    "plot_hbd_hba_comparison": ("drugscape.charts", "plot_hbd_hba_comparison"),
    "plot_lipinski_radar": ("drugscape.charts", "plot_lipinski_radar"),
    "plot_logp_comparison": ("drugscape.charts", "plot_logp_comparison"),
    "plot_mw_comparison": ("drugscape.charts", "plot_mw_comparison"),
    "plot_pass_fail_donut": ("drugscape.charts", "plot_pass_fail_donut"),
    "generate_images_zip": ("drugscape.reports", "generate_images_zip"),
    "generate_pdf_report": ("drugscape.reports", "generate_pdf_report"),
}

__all__ = list(_EXPORTS.keys())


def __getattr__(name: str) -> Any:
    if name in _EXPORTS:
        module_name, attr_name = _EXPORTS[name]
        module = import_module(module_name)
        return getattr(module, attr_name)
    raise AttributeError(f"module 'drugscape' has no attribute {name!r}")

