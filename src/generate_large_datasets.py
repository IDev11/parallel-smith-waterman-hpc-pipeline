"""
Generate large-scale DNA sequence datasets for HPC benchmarking
Creates sequences of various sizes suitable for parallel processing tests
"""

import os
import json
from sequence_generator import DNASequenceGenerator

def generate_large_datasets():
    """Generate large sequence datasets for HPC benchmarking."""
    
    # Create data directory if it doesn't exist
    os.makedirs('../data', exist_ok=True)
    
    print("=" * 70)
    print("GENERATING LARGE-SCALE DNA SEQUENCE DATASETS FOR HPC")
    print("=" * 70)
    
    datasets = {}
    
    # Configuration for large-scale benchmarking
    configs = [
        # (length, num_pairs, description)
        (100, 50, "Small sequences, many pairs"),
        (500, 50, "Medium sequences, many pairs"),
        (1000, 50, "Large sequences, many pairs"),
        (2000, 30, "Very large sequences, moderate pairs"),
        (5000, 20, "Huge sequences, fewer pairs"),
        (10000, 10, "Massive sequences, few pairs"),
    ]
    
    for length, num_pairs, description in configs:
        print(f"\n>>> Generating {description}")
        print(f"    Length: {length} bp, Pairs: {num_pairs}")
        
        # Generate sequence pairs
        pairs = DNASequenceGenerator.generate_test_dataset(
            base_length=length,
            num_pairs=num_pairs,
            similarity_range=(0.65, 0.90),
            seed=42
        )
        
        # Save as FASTA
        fasta_file = f'../data/sequences_{length}bp_{num_pairs}pairs.fasta'
        DNASequenceGenerator.save_sequences_to_fasta(pairs, fasta_file)
        
        # Store metadata
        datasets[f"{length}bp_{num_pairs}pairs"] = {
            "length": length,
            "num_pairs": num_pairs,
            "description": description,
            "fasta_file": fasta_file,
            "total_sequences": num_pairs * 2,
            "estimated_comparisons": num_pairs
        }
        
        print(f"    ✓ Saved to: {fasta_file}")
        print(f"    Total sequences: {num_pairs * 2}")
        print(f"    Total base pairs: ~{length * num_pairs * 2:,}")
    
    # Save metadata as JSON
    metadata_file = '../data/dataset_metadata.json'
    with open(metadata_file, 'w') as f:
        json.dump(datasets, f, indent=2)
    
    print("\n" + "=" * 70)
    print("DATASET GENERATION COMPLETE")
    print("=" * 70)
    print(f"\nGenerated {len(configs)} datasets with total:")
    
    total_sequences = sum(d['total_sequences'] for d in datasets.values())
    total_pairs = sum(d['num_pairs'] for d in datasets.values())
    total_bp = sum(d['length'] * d['total_sequences'] for d in datasets.values())
    
    print(f"  - Total sequence pairs: {total_pairs}")
    print(f"  - Total individual sequences: {total_sequences}")
    print(f"  - Total base pairs: ~{total_bp:,}")
    print(f"\nMetadata saved to: {metadata_file}")
    print(f"FASTA files saved to: ../data/")
    
    # Generate extra-large dataset for stress testing
    print("\n" + "=" * 70)
    print("GENERATING EXTRA-LARGE STRESS TEST DATASET")
    print("=" * 70)
    
    stress_configs = [
        (20000, 5, "Stress test: 20k bp sequences"),
        (50000, 3, "Stress test: 50k bp sequences"),
    ]
    
    for length, num_pairs, description in stress_configs:
        print(f"\n>>> {description}")
        print(f"    Length: {length} bp, Pairs: {num_pairs}")
        print(f"    WARNING: These will require significant memory and time")
        
        pairs = DNASequenceGenerator.generate_test_dataset(
            base_length=length,
            num_pairs=num_pairs,
            similarity_range=(0.70, 0.85),
            seed=42
        )
        
        fasta_file = f'../data/stress_test_{length}bp_{num_pairs}pairs.fasta'
        DNASequenceGenerator.save_sequences_to_fasta(pairs, fasta_file)
        
        print(f"    ✓ Saved to: {fasta_file}")
    
    print("\n" + "=" * 70)
    print("ALL DATASETS READY FOR HPC BENCHMARKING!")
    print("=" * 70)


if __name__ == "__main__":
    generate_large_datasets()
