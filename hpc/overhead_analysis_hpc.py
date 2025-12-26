"""
HPC Version: Overhead analysis with large datasets
"""

import time
import sys
import os
import numpy as np
from multiprocessing import Pool, cpu_count

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from smith_waterman_sequential import SmithWatermanSequential
from smith_waterman_parallel import SmithWatermanParallel


def read_fasta_pairs(fasta_file: str):
    """Read sequence pairs from FASTA file."""
    pairs = []
    sequences = []
    
    with open(fasta_file, 'r') as f:
        current_seq = ""
        for line in f:
            line = line.strip()
            if line.startswith('>'):
                if current_seq:
                    sequences.append(current_seq)
                    current_seq = ""
            else:
                current_seq += line
        
        if current_seq:
            sequences.append(current_seq)
    
    for i in range(0, len(sequences), 2):
        if i + 1 < len(sequences):
            pairs.append((sequences[i], sequences[i+1]))
    
    return pairs


def measure_overhead():
    """Measure parallelization overhead with real large datasets."""
    
    print("\n" + "=" * 80)
    print("HPC OVERHEAD ANALYSIS")
    print("=" * 80)
    
    # Measure fixed overhead
    print("\n1. PROCESS POOL CREATION OVERHEAD:")
    start = time.perf_counter()
    with Pool(processes=cpu_count()) as pool:
        pass
    overhead_time = (time.perf_counter() - start) * 1000
    print(f"   Pool creation: {overhead_time:.2f} ms")
    
    # Test with small sequences from 100bp dataset
    small_fasta = '../data/sequences_100bp_50pairs.fasta'
    if os.path.exists(small_fasta):
        print(f"\n2. TESTING WITH SMALL SEQUENCES (100bp):")
        pairs = read_fasta_pairs(small_fasta)[:10]  # Use first 10 pairs
        
        sw_seq = SmithWatermanSequential()
        sw_par = SmithWatermanParallel(auto_select=False)
        
        # Sequential
        start = time.perf_counter()
        for seq1, seq2 in pairs:
            sw_seq.align(seq1, seq2)
        time_seq = (time.perf_counter() - start) * 1000
        
        # Parallel
        start = time.perf_counter()
        for seq1, seq2 in pairs:
            sw_par.align(seq1, seq2)
        time_par = (time.perf_counter() - start) * 1000
        
        print(f"   Sequential: {time_seq:.2f} ms")
        print(f"   Parallel: {time_par:.2f} ms")
        print(f"   Overhead impact: {time_par - time_seq:.2f} ms")
        print(f"   Speedup: {time_seq/time_par:.3f}x")
    
    # Test with large sequences
    large_fasta = '../data/sequences_5000bp_20pairs.fasta'
    if os.path.exists(large_fasta):
        print(f"\n3. TESTING WITH LARGE SEQUENCES (5000bp):")
        pairs = read_fasta_pairs(large_fasta)[:5]  # Use first 5 pairs
        
        sw_seq = SmithWatermanSequential()
        sw_par = SmithWatermanParallel(auto_select=False)
        
        # Sequential
        start = time.perf_counter()
        for seq1, seq2 in pairs:
            sw_seq.align(seq1, seq2)
        time_seq = (time.perf_counter() - start) * 1000
        
        # Parallel
        start = time.perf_counter()
        for seq1, seq2 in pairs:
            sw_par.align(seq1, seq2)
        time_par = (time.perf_counter() - start) * 1000
        
        print(f"   Sequential: {time_seq:.2f} ms")
        print(f"   Parallel: {time_par:.2f} ms")
        print(f"   Speedup: {time_seq/time_par:.3f}x")
    
    print("\n" + "=" * 80)
    print("CONCLUSION:")
    print("Overhead dominates for small sequences.")
    print("Benefits appear only with very large sequences or batch processing.")
    print("=" * 80)


if __name__ == "__main__":
    measure_overhead()
