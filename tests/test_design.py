import unittest

from linker_designer.codons import get_usage
from linker_designer.design import DesignConfig, design_linkers
from linker_designer.sequence import longest_exact_palindrome, translate_dna


class LinkerDesignerTests(unittest.TestCase):
    def test_design_translates_to_requested_linker(self):
        designs = design_linkers(["GGGGS"], DesignConfig(seed=1, candidates_per_linker=500))

        self.assertEqual(len(designs), 1)
        self.assertEqual(translate_dna(designs[0].dna), "GGGGS")

    def test_repeated_linkers_are_not_identical(self):
        designs = design_linkers(["(GGGGS)*2"], DesignConfig(count=3, seed=2, candidates_per_linker=1500))
        dna_sequences = [design.dna for design in designs]

        self.assertEqual(len(set(dna_sequences)), len(dna_sequences))
        self.assertTrue(all(translate_dna(dna) == "GGGGSGGGGS" for dna in dna_sequences))

    def test_palindrome_metric_detects_exact_reverse_complement_palindrome(self):
        self.assertEqual(longest_exact_palindrome("AAAGAATTCTTT", min_len=6), 12)

    def test_tandem_repeat_limit_can_emit_warning(self):
        designs = design_linkers(
            ["GGGGS"],
            DesignConfig(seed=1, candidates_per_linker=200, max_tandem_repeat=1),
        )

        self.assertGreater(designs[0].metrics["max_tandem_repeat_count"], 1)
        self.assertIn("tandem_repeat_above_limit", designs[0].metrics["warnings"])

    def test_avoid_sequence_penalty_steers_away_from_exact_kmers(self):
        avoid = "GGTGGCGGAGGGAGCGGTGGCGGAGGGAGC"
        designs = design_linkers(
            ["(GGGGS)*2"],
            DesignConfig(
                count=1,
                seed=3,
                candidates_per_linker=2500,
                avoid_dna_sources=(avoid,),
                avoid_k=10,
                organism="generic",
            ),
        )

        self.assertEqual(designs[0].metrics["avoid_sequence_kmer_hits"], 0)

    def test_common_organism_presets_and_aliases_are_available(self):
        presets = (
            "yeast",
            "S. cerevisiae",
            "s_cerevisiae",
            "mouse",
            "Mus musculus",
            "m_musculus",
            "cho",
            "c_griseus",
            "zebrafish",
            "d_rerio",
            "drosophila",
            "d_melanogaster",
            "arabidopsis",
            "a_thaliana",
        )

        for preset in presets:
            usage = get_usage(preset)
            self.assertIn("G", usage)
            self.assertIn("GGT", usage["G"])

        designs = design_linkers(["GGGGS"], DesignConfig(organism="yeast", seed=4, candidates_per_linker=300))
        self.assertEqual(translate_dna(designs[0].dna), "GGGGS")


if __name__ == "__main__":
    unittest.main()
