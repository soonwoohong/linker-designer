"""Core linker design algorithm."""

from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Mapping, Optional, Sequence

from .codons import AA_TO_CODONS, get_usage, normalize_codon_usage
from .sequence import (
    build_kmer_index,
    count_kmer_hits,
    count_repeated_kmers,
    gc_fraction,
    longest_common_substring,
    longest_exact_palindrome,
    longest_homopolymer,
    max_tandem_repeat,
    normalize_dna,
    normalize_protein,
    read_dna_sources,
    reverse_complement,
    translate_dna,
)


@dataclass
class DesignConfig:
    organism: str = "ecoli"
    custom_codon_usage: Optional[Mapping[str, object]] = None
    custom_codon_usage_path: Optional[str] = None
    count: Optional[int] = None
    candidates_per_linker: int = 5000
    seed: Optional[int] = None
    codon_strictness: float = 0.55
    gc_target: Optional[float] = None
    max_homopolymer: int = 4
    max_tandem_repeat: int = 2
    palindrome_min: int = 6
    repeat_k_min: int = 4
    repeat_k_max: int = 12
    cross_k: int = 8
    avoid_k: int = 10
    forbidden_motifs: tuple[str, ...] = ()
    avoid_dna_sources: tuple[str, ...] = ()
    codon_usage_weight: float = 2.0
    repeat_weight: float = 1.2
    palindrome_weight: float = 18.0
    tandem_weight: float = 9.0
    homopolymer_weight: float = 12.0
    gc_weight: float = 12.0
    cross_similarity_weight: float = 10.0
    avoid_weight: float = 45.0
    forbidden_weight: float = 10000.0

    def load_codon_usage(self) -> Dict[str, Dict[str, float]]:
        if self.custom_codon_usage is not None:
            return normalize_codon_usage(self.custom_codon_usage)
        if self.custom_codon_usage_path:
            path = Path(self.custom_codon_usage_path).expanduser()
            return normalize_codon_usage(json.loads(path.read_text()))
        return get_usage(self.organism)


@dataclass
class DesignedLinker:
    name: str
    protein: str
    dna: str
    score: float
    metrics: Dict[str, object] = field(default_factory=dict)

    def as_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "protein": self.protein,
            "dna": self.dna,
            "score": round(self.score, 3),
            "metrics": self.metrics,
        }


@dataclass
class _Candidate:
    dna: str
    score: float
    metrics: Dict[str, object]


def design_linkers(linker_proteins: Sequence[str], config: Optional[DesignConfig] = None) -> list[DesignedLinker]:
    """Design one DNA coding sequence per requested linker protein sequence."""
    if not linker_proteins:
        raise ValueError("At least one linker protein sequence is required.")

    config = config or DesignConfig()
    if config.max_tandem_repeat < 1:
        raise ValueError("max_tandem_repeat must be at least 1.")
    proteins = _expand_requested_linkers(linker_proteins, config.count)
    codon_usage = config.load_codon_usage()
    forbidden = tuple(normalize_dna(motif) for motif in config.forbidden_motifs if normalize_dna(motif))
    avoid_sequences = read_dna_sources(config.avoid_dna_sources)
    avoid_index = build_kmer_index(avoid_sequences, config.avoid_k)
    rng = random.Random(config.seed)

    designed: list[DesignedLinker] = []
    previous_dna: list[str] = []
    for index, protein in enumerate(proteins, start=1):
        candidate = _best_candidate(
            protein=protein,
            codon_usage=codon_usage,
            previous_dna=previous_dna,
            avoid_index=avoid_index,
            forbidden=forbidden,
            rng=rng,
            config=config,
        )
        linker = DesignedLinker(
            name=f"linker_{index}",
            protein=protein,
            dna=candidate.dna,
            score=candidate.score,
            metrics=candidate.metrics,
        )
        designed.append(linker)
        previous_dna.append(candidate.dna)
    return designed


def _expand_requested_linkers(raw_linkers: Sequence[str], count: Optional[int]) -> list[str]:
    normalized = [normalize_protein(linker) for linker in raw_linkers]
    if count is None:
        return normalized
    if count < 1:
        raise ValueError("--count must be at least 1.")
    if len(normalized) == count:
        return normalized
    if len(normalized) == 1:
        return normalized * count
    return [normalized[index % len(normalized)] for index in range(count)]


def _best_candidate(
    protein: str,
    codon_usage: Mapping[str, Mapping[str, float]],
    previous_dna: Sequence[str],
    avoid_index: set[str],
    forbidden: Sequence[str],
    rng: random.Random,
    config: DesignConfig,
) -> _Candidate:
    attempts = max(config.candidates_per_linker, 1)
    best: Optional[_Candidate] = None
    for _ in range(attempts):
        dna = _sample_dna(protein, codon_usage, rng, config.codon_strictness)
        candidate = _score_candidate(dna, protein, codon_usage, previous_dna, avoid_index, forbidden, config)
        if best is None or candidate.score < best.score:
            best = candidate
    assert best is not None
    return best


def _sample_dna(
    protein: str,
    codon_usage: Mapping[str, Mapping[str, float]],
    rng: random.Random,
    codon_strictness: float,
) -> str:
    strictness = max(0.0, codon_strictness)
    dna_parts: list[str] = []
    previous_codon = ""
    for aa in protein:
        codons = list(AA_TO_CODONS[aa])
        raw_weights = []
        for codon in codons:
            base_weight = max(float(codon_usage[aa].get(codon, 0.001)), 0.001)
            weight = base_weight**strictness
            if codon == previous_codon:
                weight *= 0.35
            raw_weights.append(weight)
        chosen = rng.choices(codons, weights=raw_weights, k=1)[0]
        dna_parts.append(chosen)
        previous_codon = chosen
    return "".join(dna_parts)


def _score_candidate(
    dna: str,
    protein: str,
    codon_usage: Mapping[str, Mapping[str, float]],
    previous_dna: Sequence[str],
    avoid_index: set[str],
    forbidden: Sequence[str],
    config: DesignConfig,
) -> _Candidate:
    translated = translate_dna(dna)
    if translated != protein:
        raise AssertionError(f"Internal error: {dna} translates to {translated}, expected {protein}.")

    score = 0.0
    metrics: Dict[str, object] = {}

    codon_penalty = _codon_usage_penalty(dna, protein, codon_usage)
    score += config.codon_usage_weight * codon_penalty
    metrics["codon_usage_penalty"] = round(codon_penalty, 3)

    gc = gc_fraction(dna)
    gc_target = 0.5 if config.gc_target is None else config.gc_target
    gc_penalty = abs(gc - gc_target) * len(dna)
    score += config.gc_weight * gc_penalty
    metrics["gc_fraction"] = round(gc, 3)

    homopolymer = longest_homopolymer(dna)
    if homopolymer > config.max_homopolymer:
        score += config.homopolymer_weight * (homopolymer - config.max_homopolymer) ** 2
    metrics["longest_homopolymer"] = homopolymer

    repeated = count_repeated_kmers(dna, config.repeat_k_min, config.repeat_k_max)
    score += config.repeat_weight * repeated
    metrics["repeated_internal_kmers"] = repeated

    tandem_count, tandem_unit = max_tandem_repeat(dna)
    if tandem_count > config.max_tandem_repeat:
        score += config.tandem_weight * (tandem_count - config.max_tandem_repeat) ** 2 * max(1, len(tandem_unit))
    metrics["max_tandem_repeat_count"] = tandem_count
    metrics["max_tandem_repeat_unit"] = tandem_unit

    palindrome = longest_exact_palindrome(dna, config.palindrome_min)
    if palindrome >= config.palindrome_min:
        score += config.palindrome_weight * (palindrome - config.palindrome_min + 1) ** 2
    metrics["longest_exact_palindrome"] = palindrome

    self_rc_hits = _self_reverse_complement_hits(dna, config.cross_k)
    score += config.cross_similarity_weight * self_rc_hits
    metrics["self_reverse_complement_kmers"] = self_rc_hits

    cross_hits = 0
    longest_shared = 0
    identical_to_previous = False
    for previous in previous_dna:
        if dna == previous:
            identical_to_previous = True
        cross_hits += _shared_kmer_hits(dna, previous, config.cross_k)
        cross_hits += _shared_kmer_hits(dna, reverse_complement(previous), config.cross_k)
        longest_shared = max(longest_shared, longest_common_substring(dna, previous))
        longest_shared = max(longest_shared, longest_common_substring(dna, reverse_complement(previous)))
    if identical_to_previous:
        score += config.forbidden_weight
    if longest_shared >= config.cross_k:
        score += config.cross_similarity_weight * (longest_shared - config.cross_k + 1) ** 2
    score += config.cross_similarity_weight * cross_hits
    metrics["shared_kmers_with_previous_linkers"] = cross_hits
    metrics["longest_shared_substring_with_previous_linkers"] = longest_shared
    metrics["identical_to_previous_linker"] = identical_to_previous

    avoid_hits = count_kmer_hits(dna, avoid_index, config.avoid_k)
    score += config.avoid_weight * avoid_hits
    metrics["avoid_sequence_kmer_hits"] = avoid_hits

    forbidden_hits = _forbidden_motif_hits(dna, forbidden)
    score += config.forbidden_weight * forbidden_hits
    metrics["forbidden_motif_hits"] = forbidden_hits

    metrics["warnings"] = _warnings(metrics, config)
    return _Candidate(dna=dna, score=score, metrics=metrics)


def _codon_usage_penalty(
    dna: str,
    protein: str,
    codon_usage: Mapping[str, Mapping[str, float]],
) -> float:
    penalty = 0.0
    for index, aa in enumerate(protein):
        codon = dna[index * 3 : index * 3 + 3]
        relative = max(float(codon_usage[aa].get(codon, 0.001)), 0.001)
        penalty += -math.log(relative)
    return penalty / max(len(protein), 1)


def _shared_kmer_hits(left: str, right: str, k: int) -> int:
    if len(left) < k or len(right) < k:
        return 0
    right_kmers = {right[position : position + k] for position in range(0, len(right) - k + 1)}
    return sum(1 for position in range(0, len(left) - k + 1) if left[position : position + k] in right_kmers)


def _self_reverse_complement_hits(dna: str, k: int) -> int:
    if len(dna) < k:
        return 0
    rc = reverse_complement(dna)
    return _shared_kmer_hits(dna, rc, k)


def _forbidden_motif_hits(dna: str, motifs: Sequence[str]) -> int:
    hits = 0
    for motif in motifs:
        if not motif:
            continue
        hits += dna.count(motif)
        rc = reverse_complement(motif)
        if rc != motif:
            hits += dna.count(rc)
    return hits


def _warnings(metrics: Mapping[str, object], config: DesignConfig) -> list[str]:
    warnings: list[str] = []
    if metrics["longest_homopolymer"] > config.max_homopolymer:
        warnings.append("homopolymer_above_limit")
    if metrics["max_tandem_repeat_count"] > config.max_tandem_repeat:
        warnings.append("tandem_repeat_above_limit")
    if metrics["longest_exact_palindrome"] >= config.palindrome_min:
        warnings.append("palindrome_detected")
    if metrics["identical_to_previous_linker"]:
        warnings.append("identical_to_previous_linker")
    if metrics["avoid_sequence_kmer_hits"]:
        warnings.append("matches_avoid_sequence_kmers")
    if metrics["forbidden_motif_hits"]:
        warnings.append("contains_forbidden_motif")
    return warnings
