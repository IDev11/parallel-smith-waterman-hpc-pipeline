"""
Smith-Waterman Algorithm - Sequential Implementation
Algorithm for local sequence alignment of DNA/protein sequences.
"""

import numpy as np
from typing import Tuple, List


class SmithWatermanSequential:
    """Sequential implementation of Smith-Waterman algorithm for DNA alignment."""
    
    def __init__(self, match_score: int = 2, mismatch_penalty: int = -1, gap_penalty: int = -1):
        """
        Initialize the Smith-Waterman algorithm with scoring parameters.
        
        Args:
            match_score: Score for matching nucleotides
            mismatch_penalty: Penalty for mismatching nucleotides
            gap_penalty: Penalty for gaps in alignment
        """
        self.match_score = match_score
        self.mismatch_penalty = mismatch_penalty
        self.gap_penalty = gap_penalty
        
    def _calculate_score(self, base1: str, base2: str) -> int:
        """Calculate score for aligning two bases."""
        return self.match_score if base1 == base2 else self.mismatch_penalty
    
    def align(self, seq1: str, seq2: str) -> Tuple[int, np.ndarray, str, str]:
        """
        Perform Smith-Waterman alignment on two sequences.
        
        Args:
            seq1: First DNA sequence
            seq2: Second DNA sequence
            
        Returns:
            Tuple containing:
                - max_score: Maximum alignment score
                - score_matrix: Complete scoring matrix
                - aligned_seq1: First aligned sequence with gaps
                - aligned_seq2: Second aligned sequence with gaps
        """
        m, n = len(seq1), len(seq2)
        
        # Initialize scoring matrix with zeros
        score_matrix = np.zeros((m + 1, n + 1), dtype=int)
        
        # Variables to track maximum score position
        max_score = 0
        max_pos = (0, 0)
        
        # Fill the scoring matrix
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                # Calculate scores for all possible moves
                match = score_matrix[i-1, j-1] + self._calculate_score(seq1[i-1], seq2[j-1])
                delete = score_matrix[i-1, j] + self.gap_penalty
                insert = score_matrix[i, j-1] + self.gap_penalty
                
                # Take maximum (or 0 for local alignment)
                score_matrix[i, j] = max(0, match, delete, insert)
                
                # Track maximum score
                if score_matrix[i, j] > max_score:
                    max_score = score_matrix[i, j]
                    max_pos = (i, j)
        
        # Traceback to get alignment
        aligned_seq1, aligned_seq2 = self._traceback(seq1, seq2, score_matrix, max_pos)
        
        return max_score, score_matrix, aligned_seq1, aligned_seq2
    
    def _traceback(self, seq1: str, seq2: str, score_matrix: np.ndarray, 
                   start_pos: Tuple[int, int]) -> Tuple[str, str]:
        """
        Traceback through the score matrix to construct the alignment.
        
        Args:
            seq1: First sequence
            seq2: Second sequence
            score_matrix: Completed scoring matrix
            start_pos: Position of maximum score
            
        Returns:
            Tuple of aligned sequences
        """
        aligned_seq1 = []
        aligned_seq2 = []
        
        i, j = start_pos
        
        # Traceback until we hit a cell with score 0
        while i > 0 and j > 0 and score_matrix[i, j] != 0:
            current_score = score_matrix[i, j]
            diagonal_score = score_matrix[i-1, j-1]
            up_score = score_matrix[i-1, j]
            left_score = score_matrix[i, j-1]
            
            # Determine which direction we came from
            if current_score == diagonal_score + self._calculate_score(seq1[i-1], seq2[j-1]):
                aligned_seq1.append(seq1[i-1])
                aligned_seq2.append(seq2[j-1])
                i -= 1
                j -= 1
            elif current_score == up_score + self.gap_penalty:
                aligned_seq1.append(seq1[i-1])
                aligned_seq2.append('-')
                i -= 1
            elif current_score == left_score + self.gap_penalty:
                aligned_seq1.append('-')
                aligned_seq2.append(seq2[j-1])
                j -= 1
            else:
                break
        
        # Reverse sequences (traceback goes backwards)
        return ''.join(reversed(aligned_seq1)), ''.join(reversed(aligned_seq2))
    
    def get_alignment_info(self, seq1: str, seq2: str, aligned_seq1: str, aligned_seq2: str) -> dict:
        """
        Get detailed information about the alignment.
        
        Returns:
            Dictionary with alignment statistics
        """
        matches = sum(1 for a, b in zip(aligned_seq1, aligned_seq2) if a == b and a != '-')
        mismatches = sum(1 for a, b in zip(aligned_seq1, aligned_seq2) if a != b and a != '-' and b != '-')
        gaps = aligned_seq1.count('-') + aligned_seq2.count('-')
        identity = (matches / len(aligned_seq1)) * 100 if len(aligned_seq1) > 0 else 0
        
        return {
            'seq1_length': len(seq1),
            'seq2_length': len(seq2),
            'alignment_length': len(aligned_seq1),
            'matches': matches,
            'mismatches': mismatches,
            'gaps': gaps,
            'identity_percentage': identity
        }


def main():
    """Example usage of the sequential Smith-Waterman algorithm."""
    # Example DNA sequences
    seq1 = "ACACACTA"
    seq2 = "AGCACACA"
    
    print("Smith-Waterman Sequential Algorithm")
    print("=" * 50)
    print(f"Sequence 1: {seq1}")
    print(f"Sequence 2: {seq2}")
    print()
    
    # Create and run algorithm
    sw = SmithWatermanSequential(match_score=2, mismatch_penalty=-1, gap_penalty=-1)
    max_score, score_matrix, aligned_seq1, aligned_seq2 = sw.align(seq1, seq2)
    
    # Display results
    print(f"Maximum Alignment Score: {max_score}")
    print()
    print("Aligned Sequences:")
    print(f"Seq1: {aligned_seq1}")
    print(f"Seq2: {aligned_seq2}")
    print()
    
    # Display alignment info
    info = sw.get_alignment_info(seq1, seq2, aligned_seq1, aligned_seq2)
    print("Alignment Statistics:")
    for key, value in info.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
