"""
HPC Version: Benchmark using pre-generated large datasets
Reads sequences from FASTA files instead of generating on-the-fly
"""

import time
import sys
import json
from typing import Dict, List, Tuple
import numpy as np
from multiprocessing import cpu_count
import os

# Add parent src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from smith_waterman_sequential import SmithWatermanSequential
from smith_waterman_parallel import SmithWatermanParallel


def read_fasta_pairs(fasta_file: str) -> List[Tuple[str, str]]:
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
    
    # Pair up sequences (A and B)
    for i in range(0, len(sequences), 2):
        if i + 1 < len(sequences):
            pairs.append((sequences[i], sequences[i+1]))
    
    return pairs


def benchmark_with_large_datasets():
    """Run benchmarks using pre-generated large datasets."""
    
    print("=" * 80)
    print("HPC BENCHMARK: Using Pre-Generated Large Datasets")
    print("=" * 80)
    print(f"CPU Cores: {cpu_count()}\n")
    
    # Load metadata
    metadata_file = '../data/dataset_metadata.json'
    if not os.path.exists(metadata_file):
        print(f"ERROR: {metadata_file} not found!")
        print("Please run the sequence generation step first.")
        return
    
    with open(metadata_file, 'r') as f:
        datasets = json.load(f)
    
    all_results = {
        'system_info': {
            'cpu_count': cpu_count(),
            'platform': sys.platform
        },
        'datasets': []
    }
    
    # Test each dataset
    for dataset_name, dataset_info in datasets.items():
        if 'stress_test' in dataset_name:
            print(f"Skipping stress test dataset: {dataset_name}")
            continue
            
        fasta_file = dataset_info['fasta_file']
        print(f"\n{'='*80}")
        print(f"Testing: {dataset_info['description']}")
        print(f"File: {fasta_file}")
        print(f"{'='*80}")
        
        if not os.path.exists(fasta_file):
            print(f"WARNING: File not found, skipping...")
            continue
        
        # Read sequences
        pairs = read_fasta_pairs(fasta_file)
        print(f"Loaded {len(pairs)} sequence pairs")
        
        if not pairs:
            print("No sequences found, skipping...")
            continue
        
        # Get average length
        avg_length = int(np.mean([len(s1) for s1, s2 in pairs]))
        
        # Sequential benchmark
        print(f"\nRunning sequential...")
        sw_seq = SmithWatermanSequential()
        start = time.perf_counter()
        
        seq_scores = []
        for seq1, seq2 in pairs:
            score, _, _, _ = sw_seq.align(seq1, seq2)
            seq_scores.append(score)
        
        time_seq = time.perf_counter() - start
        print(f"  ✓ Sequential: {time_seq:.3f}s ({time_seq/len(pairs)*1000:.2f}ms per pair)")
        
        # Parallel benchmark
        print(f"Running parallel...")
        sw_par = SmithWatermanParallel(auto_select=False)
        start = time.perf_counter()
        
        par_scores = []
        for seq1, seq2 in pairs:
            score, _, _, _ = sw_par.align(seq1, seq2)
            par_scores.append(score)
        
        time_par = time.perf_counter() - start
        print(f"  ✓ Parallel: {time_par:.3f}s ({time_par/len(pairs)*1000:.2f}ms per pair)")
        
        # Verify correctness
        if seq_scores == par_scores:
            print(f"  ✓ Results match!")
        else:
            print(f"  ⚠ WARNING: Results differ!")
        
        # Calculate metrics
        speedup = time_seq / time_par if time_par > 0 else 0
        efficiency = (speedup / cpu_count()) * 100
        
        print(f"\nMetrics:")
        print(f"  Speedup: {speedup:.3f}x")
        print(f"  Efficiency: {efficiency:.2f}%")
        
        all_results['datasets'].append({
            'name': dataset_name,
            'num_pairs': len(pairs),
            'avg_length': avg_length,
            'time_sequential': time_seq,
            'time_parallel': time_par,
            'speedup': speedup,
            'efficiency': efficiency
        })
    
    # Save results
    output_file = '../results/hpc_benchmark_results.json'
    os.makedirs('../results', exist_ok=True)
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n{'='*80}")
    print(f"Results saved to: {output_file}")
    print(f"{'='*80}")


if __name__ == "__main__":
    benchmark_with_large_datasets()
