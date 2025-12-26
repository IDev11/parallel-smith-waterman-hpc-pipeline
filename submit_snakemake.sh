#!/bin/bash
#SBATCH --job-name=snakemake_sw
#SBATCH --output=snakemake_%j.out
#SBATCH --error=snakemake_%j.err
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --time=03:00:00
#SBATCH --mem=4GB
#SBATCH --partition=compute

# Snakemake Controller Job for Ibn Badis HPC Cluster
# This job manages the workflow execution

echo "=========================================="
echo "Snakemake Smith-Waterman Pipeline"
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $SLURM_NODELIST"
echo "Started at: $(date)"
echo "=========================================="

# Load required modules for Ibn Badis
module load python/3.9 2>/dev/null || module load python3 2>/dev/null
# module load numpy matplotlib 2>/dev/null || true

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "Virtual environment activated"
elif [ -d ".venv" ]; then
    source .venv/bin/activate
    echo "Virtual environment activated"
fi

# Install snakemake if not present
if ! command -v snakemake &> /dev/null; then
    echo "Installing Snakemake..."
    pip install --user snakemake
fi

# Navigate to project directory
cd $SLURM_SUBMIT_DIR

# Run Snakemake with SLURM cluster execution
echo ""
echo "Starting Snakemake pipeline..."
echo "=========================================="

snakemake \
    --cores 8 \
    --jobs 4 \
    --cluster "sbatch --nodes=1 --ntasks=1 --cpus-per-task={resources.cpus} --mem={resources.mem_mb}MB --time={resources.time_min} --output=logs/slurm-%j.out --error=logs/slurm-%j.err" \
    --latency-wait 60 \
    --keep-going \
    --printshellcmds \
    --reason

# Alternative: Run locally without cluster submission (for testing)
# snakemake --cores 8 --printshellcmds

echo ""
echo "=========================================="
echo "Pipeline completed at: $(date)"
echo "Check results/ directory for outputs"
echo "Check logs/ directory for job logs"
echo "=========================================="
