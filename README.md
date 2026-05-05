# Linker Designer

`linker-designer` designs DNA coding sequences for protein linkers such as `GGGGS` or `(GGGGS)*n`.
It keeps the amino acid sequence fixed while varying synonymous codons to reduce repetitive DNA, avoid exact palindromes, and make multiple linkers in the same construct less similar to each other.

This is meant as a practical first-pass design tool for cloning. The optional `--avoid` check is a fast exact k-mer screen against supplied DNA sequences; it is useful for avoiding primer-like exact matches, but it is not a full BLAST replacement.

## Use the App

### Browser Version

The easiest way to use Linker Designer is the browser version. If the project maintainer has enabled GitHub Pages, open the published project website and use the form directly.

The browser app runs fully on your computer. No sequence is uploaded to a server.

To use the browser app from a downloaded copy of this repository, open [docs/index.html](docs/index.html) in a web browser.

### Python CLI

The command-line version is useful for scripting, batch design, and reproducible runs.

From the repository root:

```bash
python3 -m linker_designer GGGGSGGGGS --count 3 --organism ecoli --seed 7
```

Example output columns include the linker name, protein sequence, designed DNA sequence, score, GC fraction, repeat metrics, palindrome metrics, and warnings.

For JSON output:

```bash
python3 -m linker_designer "(GGGGS)*3" --count 4 --organism human --format json --seed 10
```

To avoid exact matches to existing coding DNA or plasmid sequence:

```bash
python3 -m linker_designer "(GGGGS)*2" \
  --count 3 \
  --organism ecoli \
  --avoid plasmid_or_poi_sequences.fasta \
  --avoid-k 10
```

To avoid cloning sites or other motifs:

```bash
python3 -m linker_designer GGGGSGGGGS \
  --count 2 \
  --forbidden-motif GGTCTC \
  --forbidden-motif CGTCTC
```

To make tandem repeats stricter:

```bash
python3 -m linker_designer "(GGGGS)*3" \
  --count 2 \
  --max-tandem-repeat 2
```

## Inputs

- Protein linker sequence(s): standard one-letter amino acid codes.
- Repeat shorthand: `(GGGGS)*3`, `GGGGS*3`, or `GGGGSx3`.
- Organism/codon preset: `ecoli`, `human`, `mouse`, `cho`, `yeast`, `zebrafish`, `drosophila`, `arabidopsis`, `generic`, `high_gc`, or `low_gc`.
- Optional background DNA: raw DNA, plain text, or FASTA files via `--avoid`.
- Optional forbidden DNA motifs/sites via `--forbidden-motif`.
- Optional tandem repeat limit via `--max-tandem-repeat`.

If you provide one protein sequence and `--count 5`, the program designs five distinct DNA encodings of that same linker. If you provide several linker protein sequences, it designs one per sequence unless `--count` is specified.

## Custom Codon Usage

Built-in codon usage presets are lightweight defaults. For serious construct design, use a project- or organism-specific table:

The organism presets use per-thousand codon frequencies from Kazusa/CUTG-style codon usage tables, normalized within each amino acid before sampling.

```json
{
  "G": {"GGT": 24.4, "GGC": 29.7, "GGA": 7.9, "GGG": 11.5},
  "S": {"TCT": 8.7, "TCC": 8.9, "TCA": 7.6, "TCG": 8.5, "AGT": 9.2, "AGC": 15.2}
}
```

Then run:

```bash
python3 -m linker_designer "(GGGGS)*4" --count 3 --codon-usage-json codon_usage.json
```

The JSON can be amino-acid-nested as above or codon-keyed:

```json
{"GGT": 24.4, "GGC": 29.7, "GGA": 7.9, "GGG": 11.5}
```

Missing codons are filled with a small default during normalization.

## How It Scores Designs

Lower scores are better. The scorer rewards codon usage while penalizing:

- repeated internal DNA k-mers,
- long homopolymers,
- tandem repeats,
- exact reverse-complement palindromes,
- self reverse-complement k-mers,
- similarity to previously designed linkers,
- exact k-mer matches to supplied `--avoid` DNA,
- forbidden motifs and their reverse complements.

Because the search is stochastic, use `--seed` when you want reproducible output and increase `--candidates` when you want a deeper search.

## Development

```bash
python3 -m unittest discover
```
