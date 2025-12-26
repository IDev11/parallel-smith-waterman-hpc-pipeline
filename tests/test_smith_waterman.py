"""
Unit Tests for Smith-Waterman Implementations
"""

import unittest
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from smith_waterman_sequential import SmithWatermanSequential
from smith_waterman_parallel import SmithWatermanParallel
from sequence_generator import DNASequenceGenerator


class TestSmithWatermanSequential(unittest.TestCase):
    """Test cases for sequential Smith-Waterman implementation."""
    
    def setUp(self):
        self.sw = SmithWatermanSequential()
    
    def test_identical_sequences(self):
        """Test alignment of identical sequences."""
        seq = "ACGT"
        score, _, aligned1, aligned2 = self.sw.align(seq, seq)
        self.assertGreater(score, 0)
        self.assertEqual(aligned1, aligned2)
    
    def test_completely_different_sequences(self):
        """Test alignment of completely different sequences."""
        seq1 = "AAAA"
        seq2 = "TTTT"
        score, _, _, _ = self.sw.align(seq1, seq2)
        # Score should be low or zero
        self.assertLessEqual(score, 0)
    
    def test_empty_sequences(self):
        """Test with empty sequences."""
        score, _, aligned1, aligned2 = self.sw.align("", "")
        self.assertEqual(score, 0)
        self.assertEqual(aligned1, "")
        self.assertEqual(aligned2, "")
    
    def test_single_base(self):
        """Test with single base sequences."""
        score, _, _, _ = self.sw.align("A", "A")
        self.assertGreater(score, 0)
    
    def test_known_alignment(self):
        """Test a known alignment case."""
        seq1 = "ACACACTA"
        seq2 = "AGCACACA"
        score, _, aligned1, aligned2 = self.sw.align(seq1, seq2)
        # Should find a reasonable alignment
        self.assertGreater(score, 5)
        self.assertGreater(len(aligned1), 0)
        self.assertGreater(len(aligned2), 0)


class TestSmithWatermanParallel(unittest.TestCase):
    """Test cases for parallel Smith-Waterman implementation."""
    
    def setUp(self):
        self.sw_seq = SmithWatermanSequential()
        self.sw_par = SmithWatermanParallel(num_processes=2)
    
    def test_parallel_matches_sequential(self):
        """Verify parallel implementation gives same results as sequential."""
        test_cases = [
            ("ACGT", "ACGT"),
            ("ACACACTA", "AGCACACA"),
            ("TGTTACGG", "GGTTGACTA"),
            ("AAAAA", "AAAAA")
        ]
        
        for seq1, seq2 in test_cases:
            with self.subTest(seq1=seq1, seq2=seq2):
                score_seq, _, _, _ = self.sw_seq.align(seq1, seq2)
                score_par, _, _, _ = self.sw_par.align_parallel(seq1, seq2)
                self.assertEqual(score_seq, score_par, 
                               f"Scores don't match for {seq1} vs {seq2}")
    
    def test_parallel_with_longer_sequences(self):
        """Test parallel implementation with longer sequences."""
        seq1 = DNASequenceGenerator.generate_random_sequence(100, seed=42)
        seq2 = DNASequenceGenerator.generate_similar_sequence(seq1, 0.8, seed=43)
        
        score_seq, _, _, _ = self.sw_seq.align(seq1, seq2)
        score_par, _, _, _ = self.sw_par.align_parallel(seq1, seq2)
        
        self.assertEqual(score_seq, score_par)


class TestSequenceGenerator(unittest.TestCase):
    """Test cases for DNA sequence generator."""
    
    def test_random_sequence_length(self):
        """Test that generated sequences have correct length."""
        for length in [10, 50, 100, 200]:
            seq = DNASequenceGenerator.generate_random_sequence(length, seed=42)
            self.assertEqual(len(seq), length)
    
    def test_random_sequence_bases(self):
        """Test that sequences only contain valid DNA bases."""
        seq = DNASequenceGenerator.generate_random_sequence(100, seed=42)
        valid_bases = set(['A', 'T', 'G', 'C'])
        self.assertTrue(all(base in valid_bases for base in seq))
    
    def test_similar_sequence_similarity(self):
        """Test that similar sequences have approximately correct similarity."""
        base_seq = DNASequenceGenerator.generate_random_sequence(1000, seed=42)
        target_similarity = 0.8
        similar_seq = DNASequenceGenerator.generate_similar_sequence(
            base_seq, target_similarity, seed=43
        )
        
        # Calculate actual similarity
        matches = sum(1 for a, b in zip(base_seq, similar_seq) if a == b)
        actual_similarity = matches / len(base_seq)
        
        # Should be close to target (within 10%)
        self.assertAlmostEqual(actual_similarity, target_similarity, delta=0.1)
    
    def test_mutation_introduction(self):
        """Test mutation introduction."""
        original = "AAAAAAAAAA"
        mutated = DNASequenceGenerator.introduce_mutations(
            original, num_mutations=3, mutation_types=['substitution'], seed=42
        )
        
        # Should have some differences
        differences = sum(1 for a, b in zip(original, mutated) if a != b)
        self.assertGreater(differences, 0)
    
    def test_dataset_generation(self):
        """Test generation of test datasets."""
        pairs = DNASequenceGenerator.generate_test_dataset(
            base_length=50,
            num_pairs=5,
            seed=42
        )
        
        self.assertEqual(len(pairs), 5)
        for seq1, seq2 in pairs:
            self.assertGreater(len(seq1), 0)
            self.assertGreater(len(seq2), 0)


class TestAlignmentInfo(unittest.TestCase):
    """Test alignment information calculation."""
    
    def setUp(self):
        self.sw = SmithWatermanSequential()
    
    def test_alignment_info_identical(self):
        """Test alignment info for identical sequences."""
        seq = "ACGT"
        score, _, aligned1, aligned2 = self.sw.align(seq, seq)
        info = self.sw.get_alignment_info(seq, seq, aligned1, aligned2)
        
        self.assertEqual(info['matches'], len(aligned1))
        self.assertEqual(info['identity_percentage'], 100.0)
    
    def test_alignment_info_with_gaps(self):
        """Test alignment info with gaps."""
        aligned1 = "AC-GT"
        aligned2 = "ACAGT"
        info = self.sw.get_alignment_info("ACGT", "ACAGT", aligned1, aligned2)
        
        self.assertEqual(info['gaps'], 1)
        self.assertEqual(info['alignment_length'], 5)


def run_tests():
    """Run all tests."""
    unittest.main(argv=[''], verbosity=2, exit=False)


if __name__ == '__main__':
    run_tests()
