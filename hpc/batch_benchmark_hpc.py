"""
HPC Version: Batch benchmark using pre-generated large datasets
Demonstrates parallel speedup on multiple alignment pairs from FASTA files
"""

import time
import sys
import json
import os
import numpy as np
from multiprocessing import cpu_count

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from smith_waterman_sequential import SmithWatermanSequential
from smith_waterman_parallel_optimized import SmithWatermanParallelOptimized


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


def batch_benchmark_hpc():
    """Run batch processing benchmark with large pre-generated datasets."""
    
    print("\n" + "=" * 80)
    print("HPC BATCH PROCESSING BENCHMARK")
    print("=" * 80)
    print(f"CPU Cores: {cpu_count()}\n")
    
    # Load metadata
    metadata_file = '../data/dataset_metadata.json'
    if not os.path.exists(metadata_file):
        print(f"ERROR: {metadata_file} not found!")
        return
    
    with open(metadata_file, 'r') as f:
        datasets = json.load(f)
    
    results = []
    
    # Test each dataset with batch processing
    for dataset_name, dataset_info in datasets.items():
        if 'stress_test' in dataset_name:
            continue
            
        fasta_file = dataset_info['fasta_file']
        print(f"\n{'='*80}")
        print(f"Dataset: {dataset_info['description']}")
        print(f"{'='*80}")
        
        if not os.path.exists(fasta_file):
            print(f"File not found, skipping...")
            continue
        
        pairs = read_fasta_pairs(fasta_file)
        if not pairs:
            continue
            
        num_pairs = len(pairs)
        avg_length = int(np.mean([len(s1) for s1, s2 in pairs]))
        
        print(f"Loaded {num_pairs} pairs, avg length: {avg_length} bp")
        
        # Sequential processing
        print(f"\nSequential processing...")
        sw_seq = SmithWatermanSequential()
        start = time.perf_counter()
        
        seq_scores = []
        for seq1, seq2 in pairs:
            score, _, _, _ = sw_seq.align(seq1, seq2)
            seq_scores.append(score)
        
        time_seq = time.perf_counter() - start
        print(f"  ✓ Completed in {time_seq:.3f}s")
        
        # Parallel batch processing
        print(f"\nParallel batch processing...")
        sw_par = SmithWatermanParallelOptimized()
        start = time.perf_counter()
        
        par_results = sw_par.align_multiple_pairs(pairs)
        par_scores = [r[0] for r in par_results]
        
        time_par = time.perf_counter() - start
        print(f"  ✓ Completed in {time_par:.3f}s")
        
        # Metrics
        speedup = time_seq / time_par
        efficiency = (speedup / cpu_count()) * 100
        time_saved = time_seq - time_par
        
        print(f"\nResults:")
        print(f"  Speedup: {speedup:.2f}x")
        print(f"  Efficiency: {efficiency:.1f}%")
        print(f"  Time saved: {time_saved:.2f}s")
        
        results.append({
            'dataset': dataset_name,
            'num_pairs': num_pairs,
            'avg_length': avg_length,
            'time_sequential': time_seq,
            'time_parallel': time_par,
            'speedup': speedup,
            'efficiency': efficiency,
            'time_saved': time_saved
        })
    
    # Save results
    output_file = '../results/hpc_batch_results.json'
    os.makedirs('../results', exist_ok=True)
    
    output_data = {
        'cpu_count': cpu_count(),
        'results': results
    }
    
    with open(output_file, 'w') as f:
        json.dump(output_data, f, indent=2)
    
    print(f"\n{'='*80}")
    print(f"Results saved to: {output_file}")
    print(f"{'='*80}")


if __name__ == "__main__":
    batch_benchmark_hpc()
