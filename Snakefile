"""
Snakemake workflow for Smith-Waterman parallel algorithm benchmarking
Run on Ibn Badis HPC cluster with: snakemake --profile slurm_profile/
"""

import os

# Configuration
RESULTS_DIR = "results"
SRC_DIR = "src"

# Ensure results directory exists
os.makedirs(RESULTS_DIR, exist_ok=True)

# Final target rule
rule all:
    input:
        "data/dataset_metadata.json",
        "results/hpc_benchmark_results.json",
        "results/hpc_batch_results.json",
        "results/profiling_report.txt",
        "results/overhead_analysis_hpc.txt"

# Rule 0: Generate large-scale sequence datasets
rule generate_sequences:
    output:
        "data/dataset_metadata.json",
        "data/sequences_100bp_50pairs.fasta",
        "data/sequences_500bp_50pairs.fasta",
        "data/sequences_1000bp_50pairs.fasta",
        "data/sequences_2000bp_30pairs.fasta",
        "data/sequences_5000bp_20pairs.fasta",
        "data/sequences_10000bp_10pairs.fasta",
        "data/stress_test_20000bp_5pairs.fasta",
        "data/stress_test_50000bp_3pairs.fasta"
    resources:
        cpus=1,
        mem_mb=4000,
        time_min=20
    shell:
        """
        cd {SRC_DIR}
        python generate_large_datasets.py
        """

# Rule 1: Run profiling analysis
rule profiling:
    output:
        "results/profiling_report.txt"
    resources:
        cpus=1,
        mem_mb=2000,
        time_min=10
    shell:
        """
        python {SRC_DIR}/profiling_analysis.py > {output}
        echo "Profiling completed at $(date)" >> {output}
        """

# Rule 2: Run main benchmark (anti-diagonal approach) - HPC version with large datasets
rule benchmark:
    input:
        "data/dataset_metadata.json"
    output:
        "results/hpc_benchmark_results.json"
    resources:
        cpus=8,
        mem_mb=8000,
        time_min=60
    shell:
        """
        cd hpc
        python benchmark_hpc.py
        """

# Rule 3: Run batch benchmark (multiple alignments) - HPC version with large datasets
rule batch_benchmark:
    input:
        "data/dataset_metadata.json"
    output:
        "results/hpc_batch_results.json"
    resources:
        cpus=8,
        mem_mb=8000,
        time_min=60
    shell:
        """
        cd hpc
        python batch_benchmark_hpc.py
        """

# Rule 4: Run overhead analysis - HPC version
rule overhead_analysis:
    input:
        "data/dataset_metadata.json"
    output:
        "results/overhead_analysis_hpc.txt"
    resources:
        cpus=8,
        mem_mb=4000,
        time_min=20
    shell:
        """
        cd hpc
        python overhead_analysis_hpc.py > ../results/overhead_analysis_hpc.txt
        """

# Rule 5: Demonstrate real speedup
rule real_speedup_demo:
    output:
        "results/real_speedup_demo.txt"
    resources:
        cpus=8,
        mem_mb=2000, (removed - covered by batch_benchmark)

# Rule 6: Generate all visualizations (optional - only if needed)
rule visualize:
    input:
        "results/hpc_benchmark_results.json",
        "results/hpc_batch_results.json"
    output:
        "results/hpc_visualizations.done"
    resources:
        cpus=1,
        mem_mb=2000,
        time_min=10
    shell:
        """
        echo "Visualization step - implement if needed" > {output}
    resources:
        cpus=1,
        mem_mb=1000,
        time_min=5
    shell:
        """
        python -m pytest tests/ -v > {output} 2>&1
        """

# Clean rule to remove all outputs
        """
        rm -rf results/*.json results/*.png results/*.txt
        echo "Cleaned all results"
        """

# Clean everything including generated sequences
rule clean_all:
    shell:
        """
        rm -rf results/*.json results/*.png results/*.txt
        rm -rf data/*.fasta data/*.json
        echo "Cleaned all results and generated sequence
        rm -rf results/*.json results/*.png results/*.txt
        echo "Cleaned all results"
        """
