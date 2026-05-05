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

YEAST_USAGE = _normalized(
    {
        "F": {"TTT": 26.1, "TTC": 18.4},
        "L": {"TTA": 26.2, "TTG": 27.2, "CTT": 12.3, "CTC": 5.4, "CTA": 13.4, "CTG": 10.5},
        "I": {"ATT": 30.1, "ATC": 17.2, "ATA": 17.8},
        "M": {"ATG": 20.9},
        "V": {"GTT": 22.1, "GTC": 11.8, "GTA": 11.8, "GTG": 10.8},
        "S": {"TCT": 23.5, "TCC": 14.2, "TCA": 18.7, "TCG": 8.6, "AGT": 14.2, "AGC": 9.8},
        "P": {"CCT": 13.5, "CCC": 6.8, "CCA": 18.3, "CCG": 5.3},
        "T": {"ACT": 20.3, "ACC": 12.7, "ACA": 17.8, "ACG": 8.0},
        "A": {"GCT": 21.2, "GCC": 12.6, "GCA": 16.2, "GCG": 6.2},
        "Y": {"TAT": 18.8, "TAC": 14.8},
        "H": {"CAT": 13.6, "CAC": 7.8},
        "Q": {"CAA": 27.3, "CAG": 12.1},
        "N": {"AAT": 35.7, "AAC": 24.8},
        "K": {"AAA": 41.9, "AAG": 30.8},
        "D": {"GAT": 37.6, "GAC": 20.2},
        "E": {"GAA": 45.6, "GAG": 19.2},
        "C": {"TGT": 8.1, "TGC": 4.8},
        "W": {"TGG": 10.4},
        "R": {"CGT": 6.4, "CGC": 2.6, "CGA": 3.0, "CGG": 1.7, "AGA": 21.3, "AGG": 9.2},
        "G": {"GGT": 23.9, "GGC": 9.8, "GGA": 10.9, "GGG": 6.0},
    }
)

MOUSE_USAGE = _normalized(
    {
        "F": {"TTT": 17.2, "TTC": 21.8},
        "L": {"TTA": 6.7, "TTG": 13.4, "CTT": 13.4, "CTC": 20.2, "CTA": 8.1, "CTG": 39.5},
        "I": {"ATT": 15.4, "ATC": 22.5, "ATA": 7.4},
        "M": {"ATG": 22.8},
        "V": {"GTT": 10.7, "GTC": 15.4, "GTA": 7.4, "GTG": 28.4},
        "S": {"TCT": 16.2, "TCC": 18.1, "TCA": 11.8, "TCG": 4.2, "AGT": 12.7, "AGC": 19.7},
        "P": {"CCT": 18.4, "CCC": 18.2, "CCA": 17.3, "CCG": 6.2},
        "T": {"ACT": 13.7, "ACC": 19.0, "ACA": 16.0, "ACG": 5.6},
        "A": {"GCT": 20.0, "GCC": 26.0, "GCA": 15.8, "GCG": 6.4},
        "Y": {"TAT": 12.2, "TAC": 16.1},
        "H": {"CAT": 10.6, "CAC": 15.3},
        "Q": {"CAA": 12.0, "CAG": 34.1},
        "N": {"AAT": 15.6, "AAC": 20.3},
        "K": {"AAA": 21.9, "AAG": 33.6},
        "D": {"GAT": 21.0, "GAC": 26.0},
        "E": {"GAA": 27.0, "GAG": 39.4},
        "C": {"TGT": 11.4, "TGC": 12.3},
        "W": {"TGG": 12.5},
        "R": {"CGT": 4.7, "CGC": 9.4, "CGA": 6.6, "CGG": 10.2, "AGA": 12.1, "AGG": 12.2},
        "G": {"GGT": 11.4, "GGC": 21.2, "GGA": 16.8, "GGG": 15.2},
    }
)

CHO_USAGE = _normalized(
    {
        "F": {"TTT": 19.6, "TTC": 22.0},
        "L": {"TTA": 6.4, "TTG": 14.1, "CTT": 13.2, "CTC": 18.4, "CTA": 7.6, "CTG": 38.8},
        "I": {"ATT": 17.4, "ATC": 24.8, "ATA": 6.9},
        "M": {"ATG": 23.0},
        "V": {"GTT": 11.6, "GTC": 15.7, "GTA": 7.8, "GTG": 30.1},
        "S": {"TCT": 16.0, "TCC": 16.5, "TCA": 10.3, "TCG": 3.4, "AGT": 11.4, "AGC": 16.4},
        "P": {"CCT": 16.7, "CCC": 17.0, "CCA": 15.6, "CCG": 4.3},
        "T": {"ACT": 14.1, "ACC": 20.3, "ACA": 15.7, "ACG": 4.5},
        "A": {"GCT": 22.4, "GCC": 25.9, "GCA": 16.3, "GCG": 5.0},
        "Y": {"TAT": 13.1, "TAC": 16.4},
        "H": {"CAT": 10.2, "CAC": 12.9},
        "Q": {"CAA": 10.3, "CAG": 33.4},
        "N": {"AAT": 17.4, "AAC": 21.2},
        "K": {"AAA": 24.6, "AAG": 38.4},
        "D": {"GAT": 24.6, "GAC": 28.1},
        "E": {"GAA": 28.4, "GAG": 41.1},
        "C": {"TGT": 9.1, "TGC": 10.3},
        "W": {"TGG": 13.1},
        "R": {"CGT": 5.6, "CGC": 9.3, "CGA": 7.2, "CGG": 10.1, "AGA": 10.1, "AGG": 10.2},
        "G": {"GGT": 12.8, "GGC": 21.3, "GGA": 15.8, "GGG": 13.4},
    }
)

ZEBRAFISH_USAGE = _normalized(
    {
        "F": {"TTT": 18.2, "TTC": 20.8},
        "L": {"TTA": 7.0, "TTG": 12.3, "CTT": 12.7, "CTC": 17.0, "CTA": 6.2, "CTG": 37.6},
        "I": {"ATT": 16.5, "ATC": 23.7, "ATA": 7.7},
        "M": {"ATG": 25.5},
        "V": {"GTT": 14.1, "GTC": 14.8, "GTA": 6.7, "GTG": 28.3},
        "S": {"TCT": 16.9, "TCC": 15.2, "TCA": 13.2, "TCG": 5.6, "AGT": 13.2, "AGC": 18.4},
        "P": {"CCT": 16.6, "CCC": 12.7, "CCA": 15.7, "CCG": 8.2},
        "T": {"ACT": 14.5, "ACC": 16.2, "ACA": 17.0, "ACG": 7.4},
        "A": {"GCT": 20.9, "GCC": 19.5, "GCA": 16.6, "GCG": 8.6},
        "Y": {"TAT": 12.6, "TAC": 17.0},
        "H": {"CAT": 10.9, "CAC": 14.8},
        "Q": {"CAA": 11.8, "CAG": 33.5},
        "N": {"AAT": 16.3, "AAC": 24.1},
        "K": {"AAA": 29.3, "AAG": 30.7},
        "D": {"GAT": 24.8, "GAC": 27.8},
        "E": {"GAA": 24.4, "GAG": 42.8},
        "C": {"TGT": 11.3, "TGC": 11.2},
        "W": {"TGG": 11.6},
        "R": {"CGT": 6.9, "CGC": 9.6, "CGA": 6.7, "CGG": 6.6, "AGA": 14.3, "AGG": 10.2},
        "G": {"GGT": 13.7, "GGC": 17.2, "GGA": 21.5, "GGG": 10.0},
    }
)

DROSOPHILA_USAGE = _normalized(
    {
        "F": {"TTT": 13.2, "TTC": 21.8},
        "L": {"TTA": 4.5, "TTG": 16.1, "CTT": 9.0, "CTC": 13.8, "CTA": 8.2, "CTG": 38.2},
        "I": {"ATT": 16.6, "ATC": 22.9, "ATA": 9.5},
        "M": {"ATG": 23.6},
        "V": {"GTT": 11.0, "GTC": 13.9, "GTA": 6.4, "GTG": 27.8},
        "S": {"TCT": 7.0, "TCC": 19.6, "TCA": 7.8, "TCG": 16.6, "AGT": 11.5, "AGC": 20.4},
        "P": {"CCT": 6.9, "CCC": 18.1, "CCA": 13.5, "CCG": 15.8},
        "T": {"ACT": 9.5, "ACC": 21.3, "ACA": 11.0, "ACG": 14.4},
        "A": {"GCT": 14.4, "GCC": 33.6, "GCA": 12.8, "GCG": 14.0},
        "Y": {"TAT": 10.8, "TAC": 18.4},
        "H": {"CAT": 10.8, "CAC": 16.2},
        "Q": {"CAA": 15.6, "CAG": 36.1},
        "N": {"AAT": 21.0, "AAC": 26.2},
        "K": {"AAA": 17.0, "AAG": 39.5},
        "D": {"GAT": 27.6, "GAC": 24.6},
        "E": {"GAA": 21.1, "GAG": 42.5},
        "C": {"TGT": 5.4, "TGC": 13.2},
        "W": {"TGG": 9.9},
        "R": {"CGT": 8.8, "CGC": 18.0, "CGA": 8.4, "CGG": 8.2, "AGA": 5.1, "AGG": 6.3},
        "G": {"GGT": 13.3, "GGC": 26.7, "GGA": 18.0, "GGG": 4.7},
    }
)

ARABIDOPSIS_USAGE = _normalized(
    {
        "F": {"TTT": 21.8, "TTC": 20.7},
        "L": {"TTA": 12.7, "TTG": 20.9, "CTT": 24.1, "CTC": 16.1, "CTA": 9.9, "CTG": 9.8},
        "I": {"ATT": 21.5, "ATC": 18.5, "ATA": 12.6},
        "M": {"ATG": 24.5},
        "V": {"GTT": 27.2, "GTC": 12.8, "GTA": 9.9, "GTG": 17.4},
        "S": {"TCT": 25.2, "TCC": 11.2, "TCA": 18.3, "TCG": 9.3, "AGT": 14.0, "AGC": 11.3},
        "P": {"CCT": 18.7, "CCC": 5.3, "CCA": 16.1, "CCG": 8.6},
        "T": {"ACT": 17.5, "ACC": 10.3, "ACA": 15.7, "ACG": 7.7},
        "A": {"GCT": 28.3, "GCC": 10.3, "GCA": 17.5, "GCG": 9.0},
        "Y": {"TAT": 14.6, "TAC": 13.7},
        "H": {"CAT": 13.8, "CAC": 8.7},
        "Q": {"CAA": 19.4, "CAG": 15.2},
        "N": {"AAT": 22.3, "AAC": 20.9},
        "K": {"AAA": 30.8, "AAG": 32.7},
        "D": {"GAT": 36.6, "GAC": 17.2},
        "E": {"GAA": 34.3, "GAG": 32.2},
        "C": {"TGT": 10.5, "TGC": 7.2},
        "W": {"TGG": 12.5},
        "R": {"CGT": 9.0, "CGC": 3.8, "CGA": 6.3, "CGG": 4.9, "AGA": 19.0, "AGG": 11.0},
        "G": {"GGT": 22.2, "GGC": 9.2, "GGA": 24.2, "GGG": 10.2},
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

PRIMARY_USAGE_PRESETS = (
    "ecoli",
    "human",
    "mouse",
    "cho",
    "yeast",
    "zebrafish",
    "drosophila",
    "arabidopsis",
    "generic",
    "high_gc",
    "low_gc",
)

BUILTIN_USAGES: Dict[str, Dict[str, Dict[str, float]]] = {
    "generic": GENERIC_USAGE,
    "balanced": GENERIC_USAGE,
    "ecoli": ECOLI_USAGE,
    "e_coli": ECOLI_USAGE,
    "e-coli": ECOLI_USAGE,
    "human": HUMAN_USAGE,
    "h_sapiens": HUMAN_USAGE,
    "homo_sapiens": HUMAN_USAGE,
    "yeast": YEAST_USAGE,
    "s_cerevisiae": YEAST_USAGE,
    "saccharomyces_cerevisiae": YEAST_USAGE,
    "mouse": MOUSE_USAGE,
    "m_musculus": MOUSE_USAGE,
    "mus_musculus": MOUSE_USAGE,
    "cho": CHO_USAGE,
    "c_griseus": CHO_USAGE,
    "cricetulus_griseus": CHO_USAGE,
    "zebrafish": ZEBRAFISH_USAGE,
    "d_rerio": ZEBRAFISH_USAGE,
    "danio_rerio": ZEBRAFISH_USAGE,
    "drosophila": DROSOPHILA_USAGE,
    "d_melanogaster": DROSOPHILA_USAGE,
    "drosophila_melanogaster": DROSOPHILA_USAGE,
    "arabidopsis": ARABIDOPSIS_USAGE,
    "a_thaliana": ARABIDOPSIS_USAGE,
    "arabidopsis_thaliana": ARABIDOPSIS_USAGE,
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
    key = name.lower().replace(" ", "_").replace(".", "").replace("-", "_")
    try:
        return BUILTIN_USAGES[key]
    except KeyError as exc:
        supported = ", ".join(sorted(BUILTIN_USAGES))
        raise ValueError(f"Unknown organism/preset '{name}'. Supported presets: {supported}") from exc


def amino_acids_for_dna(dna: str) -> Iterable[str]:
    for index in range(0, len(dna), 3):
        yield CODON_TO_AA[dna[index : index + 3]]
