"use strict";

const AA_TO_CODONS = {
  A: ["GCT", "GCC", "GCA", "GCG"],
  C: ["TGT", "TGC"],
  D: ["GAT", "GAC"],
  E: ["GAA", "GAG"],
  F: ["TTT", "TTC"],
  G: ["GGT", "GGC", "GGA", "GGG"],
  H: ["CAT", "CAC"],
  I: ["ATT", "ATC", "ATA"],
  K: ["AAA", "AAG"],
  L: ["TTA", "TTG", "CTT", "CTC", "CTA", "CTG"],
  M: ["ATG"],
  N: ["AAT", "AAC"],
  P: ["CCT", "CCC", "CCA", "CCG"],
  Q: ["CAA", "CAG"],
  R: ["CGT", "CGC", "CGA", "CGG", "AGA", "AGG"],
  S: ["TCT", "TCC", "TCA", "TCG", "AGT", "AGC"],
  T: ["ACT", "ACC", "ACA", "ACG"],
  V: ["GTT", "GTC", "GTA", "GTG"],
  W: ["TGG"],
  Y: ["TAT", "TAC"]
};

const CODON_TO_AA = Object.fromEntries(
  Object.entries(AA_TO_CODONS).flatMap(([aa, codons]) => codons.map((codon) => [codon, aa]))
);

const ECOLI_RAW = {
  F: { TTT: 22.1, TTC: 16.0 },
  L: { TTA: 13.9, TTG: 13.0, CTT: 10.7, CTC: 10.8, CTA: 3.7, CTG: 52.0 },
  I: { ATT: 30.3, ATC: 24.6, ATA: 4.4 },
  M: { ATG: 27.9 },
  V: { GTT: 18.4, GTC: 15.0, GTA: 10.9, GTG: 26.4 },
  S: { TCT: 8.7, TCC: 8.9, TCA: 7.6, TCG: 8.5, AGT: 9.2, AGC: 15.2 },
  P: { CCT: 7.0, CCC: 5.5, CCA: 8.4, CCG: 22.8 },
  T: { ACT: 9.0, ACC: 22.8, ACA: 8.6, ACG: 14.4 },
  A: { GCT: 15.6, GCC: 25.5, GCA: 20.3, GCG: 32.7 },
  Y: { TAT: 16.7, TAC: 12.1 },
  H: { CAT: 12.9, CAC: 9.7 },
  Q: { CAA: 15.3, CAG: 29.2 },
  N: { AAT: 21.6, AAC: 24.6 },
  K: { AAA: 33.2, AAG: 12.1 },
  D: { GAT: 32.1, GAC: 19.1 },
  E: { GAA: 39.6, GAG: 18.6 },
  C: { TGT: 5.2, TGC: 6.1 },
  W: { TGG: 15.2 },
  R: { CGT: 20.8, CGC: 21.4, CGA: 3.8, CGG: 5.9, AGA: 2.4, AGG: 1.4 },
  G: { GGT: 24.4, GGC: 29.7, GGA: 7.9, GGG: 11.5 }
};

const HUMAN_RAW = {
  F: { TTT: 17.6, TTC: 20.3 },
  L: { TTA: 7.7, TTG: 12.9, CTT: 13.2, CTC: 19.6, CTA: 7.2, CTG: 39.6 },
  I: { ATT: 16.0, ATC: 20.8, ATA: 7.5 },
  M: { ATG: 22.0 },
  V: { GTT: 11.0, GTC: 14.5, GTA: 7.1, GTG: 28.1 },
  S: { TCT: 15.2, TCC: 17.7, TCA: 12.2, TCG: 4.4, AGT: 12.1, AGC: 19.5 },
  P: { CCT: 17.5, CCC: 19.8, CCA: 16.9, CCG: 6.9 },
  T: { ACT: 13.1, ACC: 18.9, ACA: 15.1, ACG: 6.1 },
  A: { GCT: 18.4, GCC: 27.7, GCA: 15.8, GCG: 7.4 },
  Y: { TAT: 12.2, TAC: 15.3 },
  H: { CAT: 10.9, CAC: 15.1 },
  Q: { CAA: 12.3, CAG: 34.2 },
  N: { AAT: 17.0, AAC: 19.1 },
  K: { AAA: 24.4, AAG: 31.9 },
  D: { GAT: 21.8, GAC: 25.1 },
  E: { GAA: 29.0, GAG: 39.6 },
  C: { TGT: 10.6, TGC: 12.6 },
  W: { TGG: 13.2 },
  R: { CGT: 4.5, CGC: 10.4, CGA: 6.2, CGG: 11.4, AGA: 12.2, AGG: 12.0 },
  G: { GGT: 10.8, GGC: 22.2, GGA: 16.5, GGG: 16.5 }
};

const GENERIC_RAW = Object.fromEntries(
  Object.entries(AA_TO_CODONS).map(([aa, codons]) => [
    aa,
    Object.fromEntries(codons.map((codon) => [codon, 1.0]))
  ])
);

function gcBiasRaw(preference) {
  const raw = {};
  for (const [aa, codons] of Object.entries(AA_TO_CODONS)) {
    raw[aa] = {};
    for (const codon of codons) {
      raw[aa][codon] = 0.25 + ("GC".includes(codon.at(-1)) ? preference : 1 - preference);
    }
  }
  return raw;
}

const USAGES = {
  ecoli: normalizeUsage(ECOLI_RAW),
  human: normalizeUsage(HUMAN_RAW),
  generic: normalizeUsage(GENERIC_RAW),
  high_gc: normalizeUsage(gcBiasRaw(0.75)),
  low_gc: normalizeUsage(gcBiasRaw(0.25))
};

let lastDesigns = [];

const form = document.querySelector("#design-form");
const results = document.querySelector("#results");
const message = document.querySelector("#message");
const statusPill = document.querySelector("#status-pill");
const miniMetrics = document.querySelector("#mini-metrics");
const template = document.querySelector("#result-template");

form.addEventListener("submit", (event) => {
  event.preventDefault();
  runDesign();
});

document.querySelector("#copy-tsv").addEventListener("click", () => copyText(toTsv(lastDesigns), "TSV copied"));
document.querySelector("#copy-json").addEventListener("click", () =>
  copyText(JSON.stringify(lastDesigns, null, 2), "JSON copied")
);

runDesign();

function runDesign() {
  try {
    setStatus("Designing");
    const config = readConfig();
    lastDesigns = designLinkers(config.linkers, config);
    renderDesigns(lastDesigns);
    message.textContent = "";
    setStatus("Ready");
  } catch (error) {
    lastDesigns = [];
    renderDesigns([]);
    message.textContent = error.message;
    setStatus("Check input");
  }
}

function readConfig() {
  const linkers = document
    .querySelector("#linkers")
    .value.split(/\n|,/)
    .map((item) => item.trim())
    .filter(Boolean);
  const count = parseInteger("#count", 1);
  const candidates = parseInteger("#candidates", 5000);
  const seedValue = document.querySelector("#seed").value.trim();
  const seed = seedValue ? Number.parseInt(seedValue, 10) : Math.floor(Math.random() * 2 ** 31);
  return {
    linkers,
    count,
    organism: document.querySelector("#organism").value,
    candidatesPerLinker: candidates,
    seed,
    gcTarget: parseNumber("#gc-target", 0.5),
    maxHomopolymer: parseInteger("#max-homopolymer", 4),
    palindromeMin: 6,
    repeatKMin: 4,
    repeatKMax: 12,
    crossK: parseInteger("#cross-k", 8),
    avoidK: parseInteger("#avoid-k", 10),
    codonStrictness: 0.55,
    avoidSequences: readDnaSources(document.querySelector("#avoid").value),
    forbiddenMotifs: document
      .querySelector("#forbidden")
      .value.split(/,|\s+/)
      .map(normalizeDna)
      .filter(Boolean)
  };
}

function designLinkers(rawLinkers, config) {
  if (rawLinkers.length === 0) throw new Error("Add at least one protein linker sequence.");
  const proteins = expandLinkers(rawLinkers, config.count);
  const usage = USAGES[config.organism];
  const avoidIndex = buildKmerIndex(config.avoidSequences, config.avoidK);
  const rng = mulberry32(config.seed >>> 0);
  const designs = [];
  const previousDna = [];

  proteins.forEach((protein, index) => {
    let best = null;
    for (let attempt = 0; attempt < Math.max(1, config.candidatesPerLinker); attempt += 1) {
      const dna = sampleDna(protein, usage, rng, config.codonStrictness);
      const candidate = scoreCandidate(dna, protein, usage, previousDna, avoidIndex, config);
      if (!best || candidate.score < best.score) best = candidate;
    }
    const design = {
      name: `linker_${index + 1}`,
      protein,
      dna: best.dna,
      score: round(best.score, 3),
      metrics: best.metrics
    };
    designs.push(design);
    previousDna.push(best.dna);
  });
  return designs;
}

function expandLinkers(rawLinkers, count) {
  const normalized = rawLinkers.map(normalizeProtein);
  if (normalized.length === count) return normalized;
  if (normalized.length === 1) return Array.from({ length: count }, () => normalized[0]);
  return Array.from({ length: count }, (_, index) => normalized[index % normalized.length]);
}

function sampleDna(protein, usage, rng, strictness) {
  let dna = "";
  let previousCodon = "";
  for (const aa of protein) {
    const codons = AA_TO_CODONS[aa];
    const weights = codons.map((codon) => {
      let weight = Math.max(usage[aa][codon] || 0.001, 0.001) ** Math.max(0, strictness);
      if (codon === previousCodon) weight *= 0.35;
      return weight;
    });
    const codon = weightedChoice(codons, weights, rng);
    dna += codon;
    previousCodon = codon;
  }
  return dna;
}

function scoreCandidate(dna, protein, usage, previousDna, avoidIndex, config) {
  if (translateDna(dna) !== protein) throw new Error("Internal translation error.");
  const metrics = {};
  let score = 0;

  const codonPenalty = codonUsagePenalty(dna, protein, usage);
  score += 2.0 * codonPenalty;
  metrics.codon_usage_penalty = round(codonPenalty, 3);

  const gc = gcFraction(dna);
  score += 12.0 * Math.abs(gc - config.gcTarget) * dna.length;
  metrics.gc_fraction = round(gc, 3);

  const homopolymer = longestHomopolymer(dna);
  if (homopolymer > config.maxHomopolymer) {
    score += 12.0 * (homopolymer - config.maxHomopolymer) ** 2;
  }
  metrics.longest_homopolymer = homopolymer;

  const repeated = countRepeatedKmers(dna, config.repeatKMin, config.repeatKMax);
  score += 1.2 * repeated;
  metrics.repeated_internal_kmers = repeated;

  const tandem = maxTandemRepeat(dna);
  if (tandem.count > 2) score += 9.0 * (tandem.count - 2) ** 2 * Math.max(1, tandem.unit.length);
  metrics.max_tandem_repeat_count = tandem.count;
  metrics.max_tandem_repeat_unit = tandem.unit;

  const palindrome = longestExactPalindrome(dna, config.palindromeMin);
  if (palindrome >= config.palindromeMin) score += 18.0 * (palindrome - config.palindromeMin + 1) ** 2;
  metrics.longest_exact_palindrome = palindrome;

  const selfRcHits = sharedKmerHits(dna, reverseComplement(dna), config.crossK);
  score += 10.0 * selfRcHits;
  metrics.self_reverse_complement_kmers = selfRcHits;

  let crossHits = 0;
  let longestShared = 0;
  let identical = false;
  for (const previous of previousDna) {
    if (dna === previous) identical = true;
    crossHits += sharedKmerHits(dna, previous, config.crossK);
    crossHits += sharedKmerHits(dna, reverseComplement(previous), config.crossK);
    longestShared = Math.max(longestShared, longestCommonSubstring(dna, previous));
    longestShared = Math.max(longestShared, longestCommonSubstring(dna, reverseComplement(previous)));
  }
  if (identical) score += 10000.0;
  if (longestShared >= config.crossK) score += 10.0 * (longestShared - config.crossK + 1) ** 2;
  score += 10.0 * crossHits;
  metrics.shared_kmers_with_previous_linkers = crossHits;
  metrics.longest_shared_substring_with_previous_linkers = longestShared;
  metrics.identical_to_previous_linker = identical;

  const avoidHits = countKmerHits(dna, avoidIndex, config.avoidK);
  score += 45.0 * avoidHits;
  metrics.avoid_sequence_kmer_hits = avoidHits;

  const forbiddenHits = forbiddenMotifHits(dna, config.forbiddenMotifs);
  score += 10000.0 * forbiddenHits;
  metrics.forbidden_motif_hits = forbiddenHits;
  metrics.warnings = warnings(metrics, config);

  return { dna, score, metrics };
}

function normalizeUsage(raw) {
  const result = {};
  for (const [aa, codons] of Object.entries(AA_TO_CODONS)) {
    const values = Object.fromEntries(codons.map((codon) => [codon, Number(raw[aa]?.[codon] || 1.0)]));
    const maxValue = Math.max(...Object.values(values), 1.0);
    result[aa] = Object.fromEntries(
      Object.entries(values).map(([codon, value]) => [codon, Math.max(value / maxValue, 0.001)])
    );
  }
  return result;
}

function normalizeProtein(raw) {
  let sequence = raw.trim().toUpperCase().replace(/\s+/g, "");
  sequence = expandRepeatExpression(sequence).replace(/-/g, "");
  const invalid = [...new Set(sequence.split("").filter((aa) => !(aa in AA_TO_CODONS)))];
  if (invalid.length) throw new Error(`Unsupported amino acid letters: ${invalid.join(", ")}`);
  if (!sequence) throw new Error("Protein linker sequence is empty.");
  return sequence;
}

function expandRepeatExpression(sequence) {
  const patterns = [/^\(([A-Z]+)\)\*(\d+)$/, /^([A-Z]+)\*(\d+)$/, /^([A-Z]+)X(\d+)$/];
  for (const pattern of patterns) {
    const match = sequence.match(pattern);
    if (match) return match[1].repeat(Number.parseInt(match[2], 10));
  }
  return sequence;
}

function normalizeDna(raw) {
  return raw.replace(/[^ACGTUacgtu]/g, "").toUpperCase().replace(/U/g, "T");
}

function readDnaSources(text) {
  if (!text.trim()) return [];
  if (!text.includes(">")) return [normalizeDna(text)].filter(Boolean);
  const sequences = [];
  let current = "";
  for (const line of text.split(/\r?\n/)) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    if (trimmed.startsWith(">")) {
      if (current) sequences.push(normalizeDna(current));
      current = "";
    } else {
      current += trimmed;
    }
  }
  if (current) sequences.push(normalizeDna(current));
  return sequences.filter(Boolean);
}

function translateDna(dna) {
  let protein = "";
  for (let index = 0; index < dna.length; index += 3) {
    protein += CODON_TO_AA[dna.slice(index, index + 3)] || "?";
  }
  return protein;
}

function reverseComplement(dna) {
  const complement = { A: "T", C: "G", G: "C", T: "A" };
  return dna
    .split("")
    .reverse()
    .map((base) => complement[base] || "")
    .join("");
}

function gcFraction(dna) {
  const gc = dna.split("").filter((base) => base === "G" || base === "C").length;
  return dna.length ? gc / dna.length : 0;
}

function longestHomopolymer(dna) {
  let best = 0;
  let current = 0;
  let previous = "";
  for (const base of dna) {
    current = base === previous ? current + 1 : 1;
    best = Math.max(best, current);
    previous = base;
  }
  return best;
}

function longestExactPalindrome(dna, minLength) {
  let best = 0;
  for (let length = minLength; length <= dna.length; length += 1) {
    for (let start = 0; start <= dna.length - length; start += 1) {
      const window = dna.slice(start, start + length);
      if (window === reverseComplement(window)) best = length;
    }
  }
  return best;
}

function maxTandemRepeat(dna) {
  let best = { count: 1, unit: "" };
  for (let unitLength = 1; unitLength <= Math.min(6, dna.length); unitLength += 1) {
    for (let start = 0; start <= dna.length - unitLength; start += 1) {
      const unit = dna.slice(start, start + unitLength);
      let count = 1;
      let cursor = start + unitLength;
      while (cursor + unitLength <= dna.length && dna.slice(cursor, cursor + unitLength) === unit) {
        count += 1;
        cursor += unitLength;
      }
      if (count > best.count || (count === best.count && unit.length > best.unit.length)) {
        best = { count, unit };
      }
    }
  }
  return best;
}

function countRepeatedKmers(dna, minK, maxK) {
  let repeated = 0;
  for (let k = minK; k <= Math.min(maxK, dna.length); k += 1) {
    const counts = new Map();
    for (let index = 0; index <= dna.length - k; index += 1) {
      const kmer = dna.slice(index, index + k);
      counts.set(kmer, (counts.get(kmer) || 0) + 1);
    }
    for (const count of counts.values()) {
      if (count > 1) repeated += count - 1;
    }
  }
  return repeated;
}

function buildKmerIndex(sequences, k) {
  const index = new Set();
  for (const sequence of sequences) {
    for (const source of [sequence, reverseComplement(sequence)]) {
      for (let position = 0; position <= source.length - k; position += 1) {
        index.add(source.slice(position, position + k));
      }
    }
  }
  return index;
}

function countKmerHits(dna, index, k) {
  if (!index.size || dna.length < k) return 0;
  let hits = 0;
  for (let position = 0; position <= dna.length - k; position += 1) {
    if (index.has(dna.slice(position, position + k))) hits += 1;
  }
  return hits;
}

function sharedKmerHits(left, right, k) {
  if (left.length < k || right.length < k) return 0;
  const rightKmers = new Set();
  for (let position = 0; position <= right.length - k; position += 1) {
    rightKmers.add(right.slice(position, position + k));
  }
  let hits = 0;
  for (let position = 0; position <= left.length - k; position += 1) {
    if (rightKmers.has(left.slice(position, position + k))) hits += 1;
  }
  return hits;
}

function longestCommonSubstring(left, right) {
  let previous = Array(right.length + 1).fill(0);
  let best = 0;
  for (let leftIndex = 1; leftIndex <= left.length; leftIndex += 1) {
    const current = Array(right.length + 1).fill(0);
    for (let rightIndex = 1; rightIndex <= right.length; rightIndex += 1) {
      if (left[leftIndex - 1] === right[rightIndex - 1]) {
        current[rightIndex] = previous[rightIndex - 1] + 1;
        best = Math.max(best, current[rightIndex]);
      }
    }
    previous = current;
  }
  return best;
}

function codonUsagePenalty(dna, protein, usage) {
  let penalty = 0;
  for (let index = 0; index < protein.length; index += 1) {
    const aa = protein[index];
    const codon = dna.slice(index * 3, index * 3 + 3);
    penalty += -Math.log(Math.max(usage[aa][codon] || 0.001, 0.001));
  }
  return penalty / Math.max(1, protein.length);
}

function forbiddenMotifHits(dna, motifs) {
  let hits = 0;
  for (const motif of motifs) {
    if (!motif) continue;
    hits += countOccurrences(dna, motif);
    const rc = reverseComplement(motif);
    if (rc !== motif) hits += countOccurrences(dna, rc);
  }
  return hits;
}

function countOccurrences(text, pattern) {
  let hits = 0;
  let cursor = text.indexOf(pattern);
  while (cursor !== -1) {
    hits += 1;
    cursor = text.indexOf(pattern, cursor + 1);
  }
  return hits;
}

function warnings(metrics, config) {
  const output = [];
  if (metrics.longest_homopolymer > config.maxHomopolymer) output.push("homopolymer");
  if (metrics.longest_exact_palindrome >= config.palindromeMin) output.push("palindrome");
  if (metrics.identical_to_previous_linker) output.push("identical");
  if (metrics.avoid_sequence_kmer_hits) output.push("avoid-hit");
  if (metrics.forbidden_motif_hits) output.push("forbidden");
  return output;
}

function weightedChoice(items, weights, rng) {
  const total = weights.reduce((sum, weight) => sum + weight, 0);
  let threshold = rng() * total;
  for (let index = 0; index < items.length; index += 1) {
    threshold -= weights[index];
    if (threshold <= 0) return items[index];
  }
  return items.at(-1);
}

function mulberry32(seed) {
  return function rng() {
    let t = (seed += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function renderDesigns(designs) {
  results.textContent = "";
  const warningCount = designs.reduce((total, design) => total + design.metrics.warnings.length, 0);
  miniMetrics.innerHTML = `<span>${designs.length} designs</span><span>${warningCount} warnings</span>`;

  for (const design of designs) {
    const node = template.content.cloneNode(true);
    node.querySelector("h3").textContent = design.name;
    node.querySelector(".protein").textContent = design.protein;
    node.querySelector(".score").textContent = `score ${design.score}`;
    node.querySelector(".dna").textContent = design.dna;
    const metrics = node.querySelector(".metrics");
    for (const [label, value] of [
      ["GC", design.metrics.gc_fraction],
      ["Homopolymer", design.metrics.longest_homopolymer],
      ["Palindrome", design.metrics.longest_exact_palindrome],
      ["Tandem", `${design.metrics.max_tandem_repeat_count}x ${design.metrics.max_tandem_repeat_unit || "-"}`],
      ["Shared", design.metrics.shared_kmers_with_previous_linkers],
      ["Avoid", design.metrics.avoid_sequence_kmer_hits],
      ["Forbidden", design.metrics.forbidden_motif_hits],
      ["Warnings", design.metrics.warnings.join(", ") || "-"]
    ]) {
      const wrapper = document.createElement("div");
      const dt = document.createElement("dt");
      const dd = document.createElement("dd");
      dt.textContent = label;
      dd.textContent = String(value);
      wrapper.append(dt, dd);
      metrics.append(wrapper);
    }
    results.append(node);
  }
}

async function copyText(text, successMessage) {
  if (!text) {
    setStatus("Nothing to copy");
    return;
  }
  try {
    await navigator.clipboard.writeText(text);
    setStatus(successMessage);
  } catch {
    setStatus("Copy blocked");
  }
}

function toTsv(designs) {
  const header = [
    "name",
    "protein",
    "dna",
    "score",
    "gc_fraction",
    "longest_homopolymer",
    "longest_exact_palindrome",
    "shared_kmers_with_previous_linkers",
    "avoid_sequence_kmer_hits",
    "warnings"
  ];
  const rows = designs.map((design) =>
    [
      design.name,
      design.protein,
      design.dna,
      design.score,
      design.metrics.gc_fraction,
      design.metrics.longest_homopolymer,
      design.metrics.longest_exact_palindrome,
      design.metrics.shared_kmers_with_previous_linkers,
      design.metrics.avoid_sequence_kmer_hits,
      design.metrics.warnings.join(",")
    ].join("\t")
  );
  return [header.join("\t"), ...rows].join("\n");
}

function parseInteger(selector, fallback) {
  const value = Number.parseInt(document.querySelector(selector).value, 10);
  return Number.isFinite(value) ? value : fallback;
}

function parseNumber(selector, fallback) {
  const value = Number.parseFloat(document.querySelector(selector).value);
  return Number.isFinite(value) ? value : fallback;
}

function round(value, digits) {
  const factor = 10 ** digits;
  return Math.round(value * factor) / factor;
}

function setStatus(text) {
  statusPill.textContent = text;
}
