"""Command-line interface for linker-designer."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from typing import Iterable, Optional

from .codons import PRIMARY_USAGE_PRESETS
from .design import DesignConfig, design_linkers


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="linker-design",
        description="Design non-identical, low-repeat DNA coding sequences for protein linkers.",
    )
    parser.add_argument(
        "linkers",
        nargs="+",
        help="Protein linker sequence(s), e.g. GGGGS, GGGGSGGGGS, or '(GGGGS)*3'.",
    )
    parser.add_argument(
        "-n",
        "--count",
        type=int,
        help="Total number of linker DNA designs to produce. If one protein linker is supplied, it is repeated.",
    )
    parser.add_argument(
        "-o",
        "--organism",
        default="ecoli",
        help=f"Codon usage preset. Built-ins: {', '.join(PRIMARY_USAGE_PRESETS)}. Default: ecoli.",
    )
    parser.add_argument(
        "--codon-usage-json",
        help="Path to a custom codon usage JSON. Accepts either codon-keyed or amino-acid-nested weights.",
    )
    parser.add_argument(
        "--avoid",
        action="append",
        default=[],
        help="DNA sequence or FASTA/plain-text file to avoid by exact k-mer matching. May be repeated.",
    )
    parser.add_argument(
        "--avoid-k",
        type=int,
        default=10,
        help="Exact k-mer length used to avoid matches to background DNA. Default: 10.",
    )
    parser.add_argument(
        "--forbidden-motif",
        action="append",
        default=[],
        help="DNA motif/site to heavily penalize, e.g. GGTCTC for BsaI. May be repeated.",
    )
    parser.add_argument(
        "--candidates",
        type=int,
        default=5000,
        help="Random candidate DNA sequences sampled per linker. Larger is slower but searches better.",
    )
    parser.add_argument(
        "--codon-strictness",
        type=float,
        default=0.55,
        help="How strongly sampling favors preferred codons. 0 is uniform, 1 is usage-weighted. Default: 0.55.",
    )
    parser.add_argument(
        "--gc-target",
        type=float,
        help="Target GC fraction for the linker DNA, e.g. 0.50.",
    )
    parser.add_argument(
        "--max-homopolymer",
        type=int,
        default=4,
        help="Preferred maximum homopolymer length before penalties apply. Default: 4.",
    )
    parser.add_argument(
        "--max-tandem-repeat",
        type=int,
        default=2,
        help="Preferred maximum adjacent repeat count before penalties apply. Default: 2.",
    )
    parser.add_argument(
        "--palindrome-min",
        type=int,
        default=6,
        help="Minimum exact reverse-complement palindrome length to penalize. Default: 6.",
    )
    parser.add_argument(
        "--cross-k",
        type=int,
        default=8,
        help="Exact k-mer length for self and inter-linker similarity penalties. Default: 8.",
    )
    parser.add_argument("--seed", type=int, help="Random seed for reproducible designs.")
    parser.add_argument(
        "--format",
        choices=("tsv", "json"),
        default="tsv",
        help="Output format. Default: tsv.",
    )
    return parser


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        config = DesignConfig(
            organism=args.organism,
            custom_codon_usage_path=args.codon_usage_json,
            count=args.count,
            candidates_per_linker=args.candidates,
            seed=args.seed,
            codon_strictness=args.codon_strictness,
            gc_target=args.gc_target,
            max_homopolymer=args.max_homopolymer,
            max_tandem_repeat=args.max_tandem_repeat,
            palindrome_min=args.palindrome_min,
            cross_k=args.cross_k,
            avoid_k=args.avoid_k,
            forbidden_motifs=tuple(args.forbidden_motif),
            avoid_dna_sources=tuple(args.avoid),
        )
        designs = design_linkers(args.linkers, config)
    except Exception as exc:  # noqa: BLE001 - CLI should print clean user-facing errors.
        print(f"linker-design: error: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps([design.as_dict() for design in designs], indent=2))
    else:
        _write_tsv(designs)
    return 0


def _write_tsv(designs) -> None:
    fieldnames = [
        "name",
        "protein",
        "dna",
        "score",
        "gc_fraction",
        "longest_homopolymer",
        "longest_exact_palindrome",
        "max_tandem_repeat_count",
        "max_tandem_repeat_unit",
        "shared_kmers_with_previous_linkers",
        "avoid_sequence_kmer_hits",
        "warnings",
    ]
    writer = csv.DictWriter(sys.stdout, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    for design in designs:
        row = {
            "name": design.name,
            "protein": design.protein,
            "dna": design.dna,
            "score": round(design.score, 3),
            "warnings": ",".join(design.metrics.get("warnings", [])),
        }
        for field in fieldnames:
            if field != "warnings" and field in design.metrics:
                row[field] = design.metrics[field]
        writer.writerow(row)


if __name__ == "__main__":
    raise SystemExit(main())
