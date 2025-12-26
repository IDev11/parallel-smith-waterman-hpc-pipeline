# Running Smith-Waterman Pipeline on Ibn Badis HPC Cluster

## Overview
This guide explains how to run the Smith-Waterman parallel algorithm benchmarks on the Ibn Badis HPC cluster using Snakemake.

## Setup

### 1. Transfer Files to Ibn Badis

```bash
# From your local machine
scp -r PROJETFINALE/ username@ibnbadis.cerist.dz:~/
```

Or use rsync for incremental transfers:
```bash
rsync -avz --progress PROJETFINALE/ username@ibnbadis.cerist.dz:~/PROJETFINALE/
```

### 2. Connect to Ibn Badis

```bash
ssh username@ibnbadis.cerist.dz
cd ~/PROJETFINALE
```

### 3. Setup Python Environment

```bash
# Load Python module (adjust version as available on Ibn Badis)
module load python/3.9
# or
module load python3

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install numpy matplotlib snakemake
```

### 4. Create Logs Directory

```bash
mkdir -p logs
```

## Running the Pipeline

### Method 1: Using Snakemake with SLURM (Recommended)

Submit the Snakemake controller job:

```bash
sbatch submit_snakemake.sh
```

This will:
- Launch a Snakemake controller job
- Automatically submit subjobs for each benchmark
- Manage dependencies between tasks
- Collect all results

Monitor progress:
```bash
# Check job status
squeue -u $USER

# Watch main log
tail -f snakemake_*.out

# Check individual job logs
ls logs/
```

### Method 2: Direct SLURM Submission (Original)

```bash
sbatch run_slurm.sh
```

### Method 3: Local Testing (Before Cluster Submission)

Test the pipeline on a login node or your local machine:

```bash
bash run_local.sh
```

## Pipeline Steps

The Snakemake pipeline executes:

1. **Profiling** (1 CPU, 10 min) - Identifies bottlenecks
2. **Benchmark** (8 CPUs, 30 min) - Anti-diagonal approach
3. **Batch Benchmark** (8 CPUs, 30 min) - Multiple alignments
4. **Overhead Analysis** (8 CPUs, 15 min) - Analyzes parallel overhead
5. **Real Speedup Demo** (8 CPUs, 15 min) - Demonstrates actual speedup
6. **Visualization** (1 CPU, 10 min) - Generates all plots

## Output Files

All results are saved to `results/`:

### JSON Data Files
- `benchmark_results.json` - Anti-diagonal benchmark data
- `batch_results.json` - Batch processing benchmark data

### Text Reports
- `profiling_report.txt` - Profiling analysis
- `overhead_analysis.txt` - Overhead analysis details
- `real_speedup_demo.txt` - Real speedup demonstration

### Visualizations (PNG)
- `speedup_analysis.png` - Speedup comparison
- `batch_speedup.png` - Batch processing speedup
- `execution_time_comparison.png` - Timing comparison
- `batch_time_comparison.png` - Batch timing
- `parallel_efficiency.png` - Efficiency metrics
- `batch_efficiency.png` - Batch efficiency
- `batch_time_saved.png` - Time savings visualization

## Monitoring and Debugging

### Check Snakemake Status

```bash
# View workflow DAG (requires graphviz)
snakemake --dag | dot -Tpng > workflow.png

# Dry run to see what will execute
snakemake --dry-run --printshellcmds

# Generate report
snakemake --report report.html
```

### Check Job Logs

```bash
# Main snakemake log
cat snakemake_*.out

# Individual job logs
ls logs/
cat logs/slurm-*.out
```

### Cancel Jobs

```bash
# Cancel all your jobs
scancel -u $USER

# Cancel specific job
scancel <job_id>
```

## Resource Requirements

| Task | CPUs | Memory | Time | Priority |
|------|------|--------|------|----------|
| Profiling | 1 | 2 GB | 10 min | Low |
| Benchmark | 8 | 4 GB | 30 min | High |
| Batch Benchmark | 8 | 4 GB | 30 min | High |
| Overhead | 8 | 2 GB | 15 min | Medium |
| Speedup Demo | 8 | 2 GB | 15 min | Medium |
| Visualization | 1 | 2 GB | 10 min | Low |

**Total estimated time**: ~60 minutes (with parallel execution)

## Cluster-Specific Notes for Ibn Badis

### Check Available Modules
```bash
module avail
module list
```

### Check Partitions
```bash
sinfo
```

### Resource Limits
Check Ibn Badis documentation for:
- Maximum job duration
- Maximum number of cores per job
- Maximum memory per node
- Queue policies

### Adjust Resources
Edit `cluster_config.yaml` or `submit_snakemake.sh` to match Ibn Badis limits.

## Troubleshooting

### Problem: Module not found
**Solution**: Adjust module names in scripts to match Ibn Badis modules

### Problem: Memory error
**Solution**: Increase memory in `cluster_config.yaml`

### Problem: Time limit exceeded
**Solution**: Increase time allocation in resource specifications

### Problem: Snakemake not found
**Solution**: Install in virtual environment: `pip install --user snakemake`

## Retrieving Results

After completion, download results to your local machine:

```bash
# From local machine
scp -r username@ibnbadis.cerist.dz:~/PROJETFINALE/results/ ./results_ibn_badis/

# Or use rsync
rsync -avz --progress username@ibnbadis.cerist.dz:~/PROJETFINALE/results/ ./results_ibn_badis/
```

## Adding to Report

After successful execution on Ibn Badis:

1. Include cluster specifications in report
2. Add section on "HPC Deployment" 
3. Compare local vs cluster results
4. Discuss scalability on cluster resources
5. Include workflow diagram (from `workflow.png`)

## Clean Up

Remove all generated results:

```bash
snakemake clean
# or
rm -rf results/*.json results/*.png results/*.txt logs/slurm-*.out
```

## Quick Reference Commands

```bash
# Submit pipeline
sbatch submit_snakemake.sh

# Check status
squeue -u $USER

# Monitor logs
tail -f snakemake_*.out

# Download results
scp -r username@ibnbadis.cerist.dz:~/PROJETFINALE/results/ ./
```

## Support

For Ibn Badis cluster-specific issues:
- Email: support@cerist.dz
- Documentation: [Ibn Badis HPC Documentation]
- Office hours: [Contact CERIST support team]
