"""
Smith-Waterman Algorithm - Parallel Implementation using Multiprocessing
Parallelized version for improved performance on large sequences.
"""

import numpy as np
from typing import Tuple, List
from multiprocessing import Pool, cpu_count
import itertools
from smith_waterman_sequential import SmithWatermanSequential


class SmithWatermanParallel(SmithWatermanSequential):
    """Parallel implementation of Smith-Waterman algorithm using diagonal wavefront parallelization."""
    
    # Threshold below which sequential is faster due to overhead
    PARALLEL_THRESHOLD = 200  # bp - sequences shorter than this use sequential
    
    def __init__(self, match_score: int = 2, mismatch_penalty: int = -1, 
                 gap_penalty: int = -1, num_processes: int = None, auto_select: bool = True):
        """
        Initialize the parallel Smith-Waterman algorithm.
        
        Args:
            match_score: Score for matching nucleotides
            mismatch_penalty: Penalty for mismatching nucleotides
            gap_penalty: Penalty for gaps in alignment
            num_processes: Number of parallel processes (default: CPU count)
            auto_select: Automatically choose sequential for small sequences (recommended)
        """
        super().__init__(match_score, mismatch_penalty, gap_penalty)
        self.num_processes = num_processes or cpu_count()
        self.auto_select = auto_select
        
    def _compute_cell(self, args: Tuple) -> Tuple[int, int, int]:
        """
        Compute a single cell in the scoring matrix.
        
        Args:
            args: Tuple containing (i, j, seq1, seq2, score_matrix subset)
            
        Returns:
            Tuple of (i, j, computed_score)
        """
        i, j, seq1, seq2, prev_scores = args
        
        # prev_scores contains: [diagonal, up, left]
        diagonal_score, up_score, left_score = prev_scores
        
        # Calculate scores for all possible moves
        match = diagonal_score + self._calculate_score(seq1[i-1], seq2[j-1])
        delete = up_score + self.gap_penalty
        insert = left_score + self.gap_penalty
        
        # Take maximum (or 0 for local alignment)
        score = max(0, match, delete, insert)
        
        return (i, j, score)
    
    def align_parallel(self, seq1: str, seq2: str) -> Tuple[int, np.ndarray, str, str]:
        """
        Perform parallel Smith-Waterman alignment using anti-diagonal wavefront method.
        
        IMPORTANT: For small sequences (< 200 bp), this is SLOWER than sequential due to:
        - Process creation overhead (~5-10 ms)
        - Inter-process communication overhead
        - Synchronization between diagonals
        
        Use align_adaptive() for automatic selection based on sequence size.
        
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
        
        # Automatic fallback to sequential for small sequences
        if self.auto_select and max(m, n) < self.PARALLEL_THRESHOLD:
            import warnings
            warnings.warn(
                f"Sequence length ({max(m, n)} bp) is below parallel threshold ({self.PARALLEL_THRESHOLD} bp). "
                f"Using sequential version (faster for small data). "
                f"Set auto_select=False to force parallel execution.",
                UserWarning
            )
            return super().align(seq1, seq2)
        
        # Initialize scoring matrix with zeros
        score_matrix = np.zeros((m + 1, n + 1), dtype=int)
        
        # Variables to track maximum score position
        max_score = 0
        max_pos = (0, 0)
        
        # Process matrix in anti-diagonal waves
        # Each anti-diagonal can be computed in parallel
        with Pool(processes=self.num_processes) as pool:
            # Total number of anti-diagonals
            num_diagonals = m + n - 1
            
            for diag in range(1, num_diagonals + 1):
                # Determine cells in this anti-diagonal
                cells = []
                
                for i in range(1, m + 1):
                    j = diag - i + 1
                    if 1 <= j <= n:
                        # Get previous scores needed for this cell
                        prev_scores = [
                            score_matrix[i-1, j-1],  # diagonal
                            score_matrix[i-1, j],    # up
                            score_matrix[i, j-1]     # left
                        ]
                        cells.append((i, j, seq1, seq2, prev_scores))
                
                # Compute all cells in this diagonal in parallel
                if cells:
                    results = pool.map(self._compute_cell, cells)
                    
                    # Update score matrix with results
                    for i, j, score in results:
                        score_matrix[i, j] = score
                        
                        # Track maximum score
                        if score > max_score:
                            max_score = score
                            max_pos = (i, j)
        
        # Traceback to get alignment (sequential part)
        aligned_seq1, aligned_seq2 = self._traceback(seq1, seq2, score_matrix, max_pos)
        
        return max_score, score_matrix, aligned_seq1, aligned_seq2


class SmithWatermanParallelChunked(SmithWatermanSequential):
    """
    Alternative parallel implementation using chunked sequence processing.
    Suitable for comparing multiple sequence pairs in parallel.
    """
    
    def __init__(self, match_score: int = 2, mismatch_penalty: int = -1, 
                 gap_penalty: int = -1, num_processes: int = None):
        super().__init__(match_score, mismatch_penalty, gap_penalty)
        self.num_processes = num_processes or cpu_count()
    
    @staticmethod
    def _align_pair(args):
        """Helper function to align a single pair of sequences."""
        seq1, seq2, match_score, mismatch_penalty, gap_penalty = args
        sw = SmithWatermanSequential(match_score, mismatch_penalty, gap_penalty)
        return sw.align(seq1, seq2)
    
    def align_multiple_pairs(self, sequence_pairs: List[Tuple[str, str]]) -> List[Tuple]:
        """
        Align multiple sequence pairs in parallel.
        
        Args:
            sequence_pairs: List of (seq1, seq2) tuples to align
            
        Returns:
            List of alignment results
        """
        # Prepare arguments for each pair
        args_list = [
            (seq1, seq2, self.match_score, self.mismatch_penalty, self.gap_penalty)
            for seq1, seq2 in sequence_pairs
        ]
        
        # Process all pairs in parallel
        with Pool(processes=self.num_processes) as pool:
            results = pool.map(self._align_pair, args_list)
        
        return results


def main():
    """Example usage of the parallel Smith-Waterman algorithm."""
    # Example DNA sequences
    seq1 = "ACACACTA"
    seq2 = "AGCACACA"
    
    print("Smith-Waterman Parallel Algorithm")
    print("=" * 50)
    print(f"Sequence 1: {seq1}")
    print(f"Sequence 2: {seq2}")
    print(f"Using {cpu_count()} CPU cores")
    print()
    
    # Create and run parallel algorithm
    sw_parallel = SmithWatermanParallel(match_score=2, mismatch_penalty=-1, gap_penalty=-1)
    max_score, score_matrix, aligned_seq1, aligned_seq2 = sw_parallel.align_parallel(seq1, seq2)
    
    # Display results
    print(f"Maximum Alignment Score: {max_score}")
    print()
    print("Aligned Sequences:")
    print(f"Seq1: {aligned_seq1}")
    print(f"Seq2: {aligned_seq2}")
    print()
    
    # Display alignment info
    info = sw_parallel.get_alignment_info(seq1, seq2, aligned_seq1, aligned_seq2)
    print("Alignment Statistics:")
    for key, value in info.items():
        print(f"  {key}: {value}")
    
    print("\n" + "=" * 50)
    print("Testing Multi-Pair Parallel Processing")
    print("=" * 50)
    
    # Test multiple pairs
    pairs = [
        ("ACACACTA", "AGCACACA"),
        ("GCATGCU", "GATTACA"),
        ("TGTTACGG", "GGTTGACTA")
    ]
    
    sw_chunked = SmithWatermanParallelChunked()
    results = sw_chunked.align_multiple_pairs(pairs)
    
    for idx, ((seq1, seq2), (score, _, al1, al2)) in enumerate(zip(pairs, results), 1):
        print(f"\nPair {idx}:")
        print(f"  Sequences: {seq1} vs {seq2}")
        print(f"  Score: {score}")
        print(f"  Alignment: {al1} / {al2}")


if __name__ == "__main__":
    main()
