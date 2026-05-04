"""Codon tables and lightweight organism presets.

The built-in organism tables are practical defaults for early design work.
For production cloning pipelines, pass a project-specific codon usage JSON
through the CLI or API.
"""

from __future__ import annotations

from typing import Dict, Iterable, Mapping


AA_TO_CODONS: Dict[str, tuple[str, ...]] = {
    "A": ("GCT", "GCC", "GCA", "GCG"),
    "C": ("TGT", "TGC"),
    "D": ("GAT", "GAC"),
    "E": ("GAA", "GAG"),
    "F": ("TTT", "TTC"),
    "G": ("GGT", "GGC", "GGA", "GGG"),
    "H": ("CAT", "CAC"),
    "I": ("ATT", "ATC", "ATA"),
    "K": ("AAA", "AAG"),
    "L": ("TTA", "TTG", "CTT", "CTC", "CTA", "CTG"),
    "M": ("ATG",),
    "N": ("AAT", "AAC"),
    "P": ("CCT", "CCC", "CCA", "CCG"),
    "Q": ("CAA", "CAG"),
    "R": ("CGT", "CGC", "CGA", "CGG", "AGA", "AGG"),
    "S": ("TCT", "TCC", "TCA", "TCG", "AGT", "AGC"),
    "T": ("ACT", "ACC", "ACA", "ACG"),
    "V": ("GTT", "GTC", "GTA", "GTG"),
    "W": ("TGG",),
    "Y": ("TAT", "TAC"),
}

CODON_TO_AA = {codon: aa for aa, codons in AA_TO_CODONS.items() for codon in codons}
SUPPORTED_AMINO_ACIDS = frozenset(AA_TO_CODONS)


def _normalized(raw: Mapping[str, Mapping[str, float]]) -> Dict[str, Dict[str, float]]:
    """Normalize codon weights to relative adaptiveness within each amino acid."""
    result: Dict[str, Dict[str, float]] = {}
    for aa, codons in AA_TO_CODONS.items():
        aa_values = {codon: float(raw.get(aa, {}).get(codon, 1.0)) for codon in codons}
        max_value = max(aa_values.values()) if aa_values else 1.0
        if max_value <= 0:
            max_value = 1.0
        result[aa] = {codon: max(value / max_value, 0.001) for codon, value in aa_values.items()}
    return result


GENERIC_USAGE = _normalized({aa: {codon: 1.0 for codon in codons} for aa, codons in AA_TO_CODONS.items()})

ECOLI_USAGE = _normalized(
    {
        "F": {"TTT": 22.1, "TTC": 16.0},
        "L": {"TTA": 13.9, "TTG": 13.0, "CTT": 10.7, "CTC": 10.8, "CTA": 3.7, "CTG": 52.0},
        "I": {"ATT": 30.3, "ATC": 24.6, "ATA": 4.4},
        "M": {"ATG": 27.9},
        "V": {"GTT": 18.4, "GTC": 15.0, "GTA": 10.9, "GTG": 26.4},
        "S": {"TCT": 8.7, "TCC": 8.9, "TCA": 7.6, "TCG": 8.5, "AGT": 9.2, "AGC": 15.2},
        "P": {"CCT": 7.0, "CCC": 5.5, "CCA": 8.4, "CCG": 22.8},
        "T": {"ACT": 9.0, "ACC": 22.8, "ACA": 8.6, "ACG": 14.4},
        "A": {"GCT": 15.6, "GCC": 25.5, "GCA": 20.3, "GCG": 32.7},
        "Y": {"TAT": 16.7, "TAC": 12.1},
        "H": {"CAT": 12.9, "CAC": 9.7},
        "Q": {"CAA": 15.3, "CAG": 29.2},
        "N": {"AAT": 21.6, "AAC": 24.6},
        "K": {"AAA": 33.2, "AAG": 12.1},
        "D": {"GAT": 32.1, "GAC": 19.1},
        "E": {"GAA": 39.6, "GAG": 18.6},
        "C": {"TGT": 5.2, "TGC": 6.1},
        "W": {"TGG": 15.2},
        "R": {"CGT": 20.8, "CGC": 21.4, "CGA": 3.8, "CGG": 5.9, "AGA": 2.4, "AGG": 1.4},
        "G": {"GGT": 24.4, "GGC": 29.7, "GGA": 7.9, "GGG": 11.5},
    }
)

HUMAN_USAGE = _normalized(
    {
        "F": {"TTT": 17.6, "TTC": 20.3},
        "L": {"TTA": 7.7, "TTG": 12.9, "CTT": 13.2, "CTC": 19.6, "CTA": 7.2, "CTG": 39.6},
        "I": {"ATT": 16.0, "ATC": 20.8, "ATA": 7.5},
        "M": {"ATG": 22.0},
        "V": {"GTT": 11.0, "GTC": 14.5, "GTA": 7.1, "GTG": 28.1},
        "S": {"TCT": 15.2, "TCC": 17.7, "TCA": 12.2, "TCG": 4.4, "AGT": 12.1, "AGC": 19.5},
        "P": {"CCT": 17.5, "CCC": 19.8, "CCA": 16.9, "CCG": 6.9},
        "T": {"ACT": 13.1, "ACC": 18.9, "ACA": 15.1, "ACG": 6.1},
        "A": {"GCT": 18.4, "GCC": 27.7, "GCA": 15.8, "GCG": 7.4},
        "Y": {"TAT": 12.2, "TAC": 15.3},
        "H": {"CAT": 10.9, "CAC": 15.1},
        "Q": {"CAA": 12.3, "CAG": 34.2},
        "N": {"AAT": 17.0, "AAC": 19.1},
        "K": {"AAA": 24.4, "AAG": 31.9},
        "D": {"GAT": 21.8, "GAC": 25.1},
        "E": {"GAA": 29.0, "GAG": 39.6},
        "C": {"TGT": 10.6, "TGC": 12.6},
        "W": {"TGG": 13.2},
        "R": {"CGT": 4.5, "CGC": 10.4, "CGA": 6.2, "CGG": 11.4, "AGA": 12.2, "AGG": 12.0},
        "G": {"GGT": 10.8, "GGC": 22.2, "GGA": 16.5, "GGG": 16.5},
    }
)


def _bias_by_third_base(gc_preference: float) -> Dict[str, Dict[str, float]]:
    raw: Dict[str, Dict[str, float]] = {}
    for aa, codons in AA_TO_CODONS.items():
        raw[aa] = {}
        for codon in codons:
            third = codon[-1]
            gc_bonus = gc_preference if third in {"G", "C"} else 1.0 - gc_preference
            raw[aa][codon] = 0.25 + gc_bonus
    return _normalized(raw)


HIGH_GC_USAGE = _bias_by_third_base(0.75)
LOW_GC_USAGE = _bias_by_third_base(0.25)

BUILTIN_USAGES: Dict[str, Dict[str, Dict[str, float]]] = {
    "generic": GENERIC_USAGE,
    "balanced": GENERIC_USAGE,
    "ecoli": ECOLI_USAGE,
    "e_coli": ECOLI_USAGE,
    "e-coli": ECOLI_USAGE,
    "human": HUMAN_USAGE,
    "h_sapiens": HUMAN_USAGE,
    "high_gc": HIGH_GC_USAGE,
    "low_gc": LOW_GC_USAGE,
}


def normalize_codon_usage(weights: Mapping[str, object]) -> Dict[str, Dict[str, float]]:
    """Accept either AA-nested or codon-keyed weights and normalize them."""
    nested: Dict[str, Dict[str, float]] = {aa: {} for aa in AA_TO_CODONS}

    for key, value in weights.items():
        key_upper = key.upper().replace("U", "T")
        if key_upper in AA_TO_CODONS and isinstance(value, Mapping):
            for codon, codon_value in value.items():
                codon_upper = str(codon).upper().replace("U", "T")
                if codon_upper not in CODON_TO_AA:
                    raise ValueError(f"Unknown codon in custom table: {codon}")
                if CODON_TO_AA[codon_upper] != key_upper:
                    raise ValueError(f"Codon {codon} does not encode amino acid {key}.")
                nested[key_upper][codon_upper] = float(codon_value)
        elif key_upper in CODON_TO_AA:
            aa = CODON_TO_AA[key_upper]
            nested[aa][key_upper] = float(value)  # type: ignore[arg-type]
        elif key_upper in {"TAA", "TAG", "TGA", "STOP", "*"}:
            continue
        else:
            raise ValueError(f"Unknown amino acid or codon in custom table: {key}")

    return _normalized(nested)


def get_usage(name: str) -> Dict[str, Dict[str, float]]:
    try:
        return BUILTIN_USAGES[name.lower()]
    except KeyError as exc:
        supported = ", ".join(sorted(BUILTIN_USAGES))
        raise ValueError(f"Unknown organism/preset '{name}'. Supported presets: {supported}") from exc


def amino_acids_for_dna(dna: str) -> Iterable[str]:
    for index in range(0, len(dna), 3):
        yield CODON_TO_AA[dna[index : index + 3]]
