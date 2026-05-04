"""Sequence parsing and sequence-level metrics."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence

from .codons import CODON_TO_AA, SUPPORTED_AMINO_ACIDS

DNA_ALPHABET = frozenset("ACGT")
COMPLEMENT = str.maketrans("ACGTacgt", "TGCAtgca")


def reverse_complement(dna: str) -> str:
    return dna.translate(COMPLEMENT)[::-1].upper()


def normalize_dna(raw: str) -> str:
    dna = re.sub(r"[^ACGTUacgtu]", "", raw).upper().replace("U", "T")
    invalid = sorted(set(dna) - DNA_ALPHABET)
    if invalid:
        raise ValueError(f"DNA contains unsupported characters: {', '.join(invalid)}")
    return dna


def normalize_protein(raw: str) -> str:
    expression = re.sub(r"\s+", "", raw).upper()
    expression = _expand_repeat_expression(expression)
    expression = expression.replace("-", "")
    invalid = sorted(set(expression) - SUPPORTED_AMINO_ACIDS)
    if invalid:
        raise ValueError(
            f"Protein linker contains unsupported amino acid letters: {', '.join(invalid)}. "
            "Use standard one-letter amino acid codes."
        )
    if not expression:
        raise ValueError("Protein linker sequence is empty.")
    return expression


def _expand_repeat_expression(expression: str) -> str:
    patterns = (
        r"^\((?P<motif>[A-Z]+)\)\*(?P<count>\d+)$",
        r"^(?P<motif>[A-Z]+)\*(?P<count>\d+)$",
        r"^(?P<motif>[A-Z]+)X(?P<count>\d+)$",
    )
    for pattern in patterns:
        match = re.match(pattern, expression)
        if match:
            return match.group("motif") * int(match.group("count"))
    return expression


def translate_dna(dna: str) -> str:
    dna = normalize_dna(dna)
    if len(dna) % 3:
        raise ValueError("DNA length is not divisible by 3.")
    try:
        return "".join(CODON_TO_AA[dna[index : index + 3]] for index in range(0, len(dna), 3))
    except KeyError as exc:
        raise ValueError(f"DNA contains a stop or unknown codon: {exc.args[0]}") from exc


def read_dna_sources(sources: Sequence[str]) -> list[str]:
    sequences: list[str] = []
    for source in sources:
        path = Path(source).expanduser()
        if path.exists():
            sequences.extend(read_fasta_or_plain(path.read_text()))
        else:
            dna = normalize_dna(source)
            if dna:
                sequences.append(dna)
    return sequences


def read_fasta_or_plain(text: str) -> list[str]:
    blocks: list[str] = []
    current: list[str] = []
    saw_header = False
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(">"):
            saw_header = True
            if current:
                blocks.append(normalize_dna("".join(current)))
                current = []
            continue
        current.append(stripped)
    if current:
        blocks.append(normalize_dna("".join(current)))
    if not saw_header and not blocks and text.strip():
        blocks.append(normalize_dna(text))
    return [block for block in blocks if block]


def gc_fraction(dna: str) -> float:
    if not dna:
        return 0.0
    dna = dna.upper()
    return (dna.count("G") + dna.count("C")) / len(dna)


def longest_homopolymer(dna: str) -> int:
    if not dna:
        return 0
    longest = 1
    current = 1
    for previous, base in zip(dna, dna[1:]):
        if base == previous:
            current += 1
            longest = max(longest, current)
        else:
            current = 1
    return longest


def longest_exact_palindrome(dna: str, min_len: int = 6) -> int:
    best = 0
    length = len(dna)
    for window_len in range(min_len, length + 1):
        for start in range(0, length - window_len + 1):
            window = dna[start : start + window_len]
            if window == reverse_complement(window):
                best = window_len
    return best


def max_tandem_repeat(dna: str, max_unit: int = 6) -> tuple[int, str]:
    best_count = 1
    best_unit = ""
    length = len(dna)
    for unit_len in range(1, min(max_unit, length) + 1):
        for start in range(0, length - unit_len + 1):
            unit = dna[start : start + unit_len]
            count = 1
            cursor = start + unit_len
            while cursor + unit_len <= length and dna[cursor : cursor + unit_len] == unit:
                count += 1
                cursor += unit_len
            if count > best_count or (count == best_count and len(unit) > len(best_unit)):
                best_count = count
                best_unit = unit
    return best_count, best_unit


def count_repeated_kmers(dna: str, k_min: int = 4, k_max: int = 12) -> int:
    repeated = 0
    for k in range(k_min, min(k_max, len(dna)) + 1):
        counts = Counter(dna[index : index + k] for index in range(0, len(dna) - k + 1))
        repeated += sum(count - 1 for count in counts.values() if count > 1)
    return repeated


def build_kmer_index(sequences: Iterable[str], k: int, include_reverse_complement: bool = True) -> set[str]:
    index: set[str] = set()
    for sequence in sequences:
        dna = normalize_dna(sequence)
        for source in (dna, reverse_complement(dna)) if include_reverse_complement else (dna,):
            for position in range(0, max(0, len(source) - k + 1)):
                index.add(source[position : position + k])
    return index


def count_kmer_hits(dna: str, kmer_index: set[str], k: int) -> int:
    if not kmer_index or len(dna) < k:
        return 0
    return sum(1 for position in range(0, len(dna) - k + 1) if dna[position : position + k] in kmer_index)


def longest_common_substring(left: str, right: str) -> int:
    if not left or not right:
        return 0
    previous = [0] * (len(right) + 1)
    best = 0
    for left_index in range(1, len(left) + 1):
        current = [0] * (len(right) + 1)
        for right_index in range(1, len(right) + 1):
            if left[left_index - 1] == right[right_index - 1]:
                current[right_index] = previous[right_index - 1] + 1
                best = max(best, current[right_index])
        previous = current
    return best
