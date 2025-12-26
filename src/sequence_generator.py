"""
DNA Sequence Generator
Generates random and semi-random DNA sequences for testing and benchmarking.
"""

import random
from typing import List, Tuple


class DNASequenceGenerator:
    """Generate DNA sequences for testing alignment algorithms."""
    
    NUCLEOTIDES = ['A', 'T', 'G', 'C']
    
    @staticmethod
    def generate_random_sequence(length: int, seed: int = None) -> str:
        """
        Generate a completely random DNA sequence.
        
        Args:
            length: Length of the sequence to generate
            seed: Random seed for reproducibility
            
        Returns:
            Random DNA sequence string
        """
        if seed is not None:
            random.seed(seed)
        
        return ''.join(random.choice(DNASequenceGenerator.NUCLEOTIDES) 
                      for _ in range(length))
    
    @staticmethod
    def generate_similar_sequence(base_sequence: str, similarity: float = 0.8, 
                                  seed: int = None) -> str:
        """
        Generate a sequence similar to a base sequence with controlled similarity.
        
        Args:
            base_sequence: The reference sequence
            similarity: Fraction of bases to keep the same (0.0 to 1.0)
            seed: Random seed for reproducibility
            
        Returns:
            Similar DNA sequence
        """
        if seed is not None:
            random.seed(seed)
        
        result = []
        for base in base_sequence:
            if random.random() < similarity:
                # Keep the same base
                result.append(base)
            else:
                # Replace with a different base
                other_bases = [b for b in DNASequenceGenerator.NUCLEOTIDES if b != base]
                result.append(random.choice(other_bases))
        
        return ''.join(result)
    
    @staticmethod
    def introduce_mutations(sequence: str, num_mutations: int, 
                           mutation_types: List[str] = None, seed: int = None) -> str:
        """
        Introduce specific mutations into a sequence.
        
        Args:
            sequence: Original sequence
            num_mutations: Number of mutations to introduce
            mutation_types: Types of mutations ['substitution', 'insertion', 'deletion']
            seed: Random seed for reproducibility
            
        Returns:
            Mutated sequence
        """
        if seed is not None:
            random.seed(seed)
        
        if mutation_types is None:
            mutation_types = ['substitution', 'insertion', 'deletion']
        
        seq_list = list(sequence)
        
        for _ in range(num_mutations):
            mutation_type = random.choice(mutation_types)
            position = random.randint(0, len(seq_list) - 1)
            
            if mutation_type == 'substitution' and seq_list:
                # Replace a base with a different one
                current_base = seq_list[position]
                other_bases = [b for b in DNASequenceGenerator.NUCLEOTIDES if b != current_base]
                seq_list[position] = random.choice(other_bases)
                
            elif mutation_type == 'insertion':
                # Insert a random base
                seq_list.insert(position, random.choice(DNASequenceGenerator.NUCLEOTIDES))
                
            elif mutation_type == 'deletion' and len(seq_list) > 1:
                # Delete a base
                seq_list.pop(position)
        
        return ''.join(seq_list)
    
    @staticmethod
    def generate_test_dataset(base_length: int, num_pairs: int = 10, 
                             similarity_range: Tuple[float, float] = (0.6, 0.9),
                             seed: int = None) -> List[Tuple[str, str]]:
        """
        Generate a dataset of sequence pairs for testing.
        
        Args:
            base_length: Average length of sequences
            num_pairs: Number of sequence pairs to generate
            similarity_range: Range of similarity between pairs (min, max)
            seed: Random seed for reproducibility
            
        Returns:
            List of (seq1, seq2) tuples
        """
        if seed is not None:
            random.seed(seed)
        
        pairs = []
        for i in range(num_pairs):
            # Generate a base sequence with some length variation
            length_variation = random.randint(-base_length // 10, base_length // 10)
            seq_length = max(base_length + length_variation, 10)
            
            seq1 = DNASequenceGenerator.generate_random_sequence(seq_length, seed=seed+i if seed else None)
            
            # Generate a similar sequence
            similarity = random.uniform(*similarity_range)
            seq2 = DNASequenceGenerator.generate_similar_sequence(seq1, similarity, seed=seed+i+1000 if seed else None)
            
            pairs.append((seq1, seq2))
        
        return pairs
    
    @staticmethod
    def generate_benchmark_dataset(length_range: List[int], seed: int = None) -> dict:
        """
        Generate a comprehensive dataset for benchmarking with varying sizes.
        
        Args:
            length_range: List of sequence lengths to test
            seed: Random seed for reproducibility
            
        Returns:
            Dictionary mapping length to list of sequence pairs
        """
        if seed is not None:
            random.seed(seed)
        
        dataset = {}
        for length in length_range:
            # Generate 5 pairs for each length
            pairs = DNASequenceGenerator.generate_test_dataset(
                base_length=length,
                num_pairs=5,
                similarity_range=(0.7, 0.9),
                seed=seed
            )
            dataset[length] = pairs
        
        return dataset
    
    @staticmethod
    def save_sequences_to_fasta(sequences: List[Tuple[str, str]], filename: str):
        """
        Save sequence pairs to a FASTA file.
        
        Args:
            sequences: List of (seq1, seq2) tuples
            filename: Output filename
        """
        with open(filename, 'w') as f:
            for idx, (seq1, seq2) in enumerate(sequences, 1):
                f.write(f">Sequence_Pair_{idx}_A\n")
                f.write(f"{seq1}\n")
                f.write(f">Sequence_Pair_{idx}_B\n")
                f.write(f"{seq2}\n")


def main():
    """Example usage of the DNA sequence generator."""
    print("DNA Sequence Generator")
    print("=" * 60)
    
    # Generate a random sequence
    print("\n1. Random Sequence:")
    random_seq = DNASequenceGenerator.generate_random_sequence(50, seed=42)
    print(f"   {random_seq}")
    
    # Generate a similar sequence
    print("\n2. Similar Sequence (80% similarity):")
    similar_seq = DNASequenceGenerator.generate_similar_sequence(random_seq, 0.8, seed=42)
    print(f"   {similar_seq}")
    
    # Calculate actual similarity
    matches = sum(1 for a, b in zip(random_seq, similar_seq) if a == b)
    actual_similarity = matches / len(random_seq)
    print(f"   Actual similarity: {actual_similarity:.2%}")
    
    # Introduce mutations
    print("\n3. Sequence with 5 mutations:")
    mutated_seq = DNASequenceGenerator.introduce_mutations(random_seq, 5, seed=42)
    print(f"   {mutated_seq}")
    
    # Generate test dataset
    print("\n4. Test Dataset (5 pairs, length ~30):")
    test_pairs = DNASequenceGenerator.generate_test_dataset(30, 5, seed=42)
    for idx, (seq1, seq2) in enumerate(test_pairs, 1):
        print(f"   Pair {idx}: {len(seq1)} bp vs {len(seq2)} bp")
    
    # Generate benchmark dataset
    print("\n5. Benchmark Dataset:")
    lengths = [50, 100, 200, 500]
    benchmark_data = DNASequenceGenerator.generate_benchmark_dataset(lengths, seed=42)
    for length, pairs in benchmark_data.items():
        print(f"   Length {length}: {len(pairs)} pairs")
    
    # Save to FASTA
    output_file = "../data/test_sequences.fasta"
    DNASequenceGenerator.save_sequences_to_fasta(test_pairs, output_file)
    print(f"\n6. Saved sequences to: {output_file}")


if __name__ == "__main__":
    main()
