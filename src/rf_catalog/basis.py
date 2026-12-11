"""The basis of an AI performance figure has two parts: precision (INT8, FP4) and sparsity (sparse, dense).

Two figures are compared part by part. A basis string is never compared as text, because
"INT8 TOPS (sparse, Base)" and "INT8 TOPS (sparse)" state the same basis in different words.
"""
from __future__ import annotations

import re

PRECISIONS = ("INT8", "FP4", "FP16", "FP32")
SPARSITIES = ("sparse", "dense")


def parse_basis(text: str | None) -> dict:
    """Return {"precision": "INT8" | ... | None, "sparsity": "sparse" | "dense" | None}. None = not stated."""
    words = set(re.findall(r"[a-z0-9]+", (text or "").lower()))
    return {
        "precision": next((p for p in PRECISIONS if p.lower() in words), None),
        "sparsity": next((s for s in SPARSITIES if s in words), None),
    }


def describe_basis(parts: dict) -> str:
    """What one side states, in words: "INT8, sparse" or "INT8, sparsity not stated"."""
    if not parts["precision"] and not parts["sparsity"]:
        return "basis not stated"
    return f"{parts['precision'] or 'precision not stated'}, {parts['sparsity'] or 'sparsity not stated'}"


def basis_conflict(first: dict, second: dict) -> str | None:
    """Name the part on which two bases differ. A part counts only when BOTH sides state it."""
    for part in ("precision", "sparsity"):
        if first[part] and second[part] and first[part] != second[part]:
            return part
    return None
