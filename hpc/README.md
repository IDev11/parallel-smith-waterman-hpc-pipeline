# HPC Folder - Ibn Badis Cluster

This folder contains HPC-optimized versions of the benchmark scripts that work with pre-generated large datasets.

## Files

### Benchmark Scripts
- **benchmark_hpc.py** - Tests anti-diagonal parallel approach with large FASTA datasets
- **batch_benchmark_hpc.py** - Tests batch processing with multiple alignment pairs
- **overhead_analysis_hpc.py** - Analyzes parallelization overhead with real datasets

### Key Differences from Local Scripts

**Local scripts (in `src/`)**:
- Generate sequences on-the-fly
- Use smaller, controlled test sizes
- Quick execution for local testing
- Used for the report results

**HPC scripts (in `hpc/`)**:
- Read from pre-generated FASTA files in `data/`
- Process large datasets (100bp to 10,000bp)
- Optimized for cluster execution
- Test scalability with real large-scale data

## Usage

These scripts are automatically called by the Snakemake pipeline:

```bash
# On Ibn Badis cluster
sbatch submit_snakemake.sh
```

Or run individually:

```bash
cd hpc
python benchmark_hpc.py
python batch_benchmark_hpc.py
python overhead_analysis_hpc.py
```

## Prerequisites

1. Generate sequences first:
   ```bash
   cd src
   python generate_large_datasets.py
   ```

2. Ensure `data/dataset_metadata.json` and FASTA files exist

## Output

Results are saved to `../results/`:
- `hpc_benchmark_results.json`
- `hpc_batch_results.json`
- `overhead_analysis_hpc.txt`
