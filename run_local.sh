#!/bin/bash
# Run Snakemake pipeline locally (without cluster submission)
# Useful for testing before submitting to Ibn Badis

echo "=========================================="
echo "Running Snakemake Pipeline Locally"
echo "=========================================="

# Create logs directory
mkdir -p logs

# Activate virtual environment if exists
if [ -d "venv" ]; then
    source venv/bin/activate
elif [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Install dependencies if needed
pip install snakemake numpy matplotlib

# Run Snakemake with local execution
snakemake \
    --cores 8 \
    --printshellcmds \
    --reason \
    --keep-going

echo ""
echo "=========================================="
echo "Pipeline completed!"
echo "Results available in results/ directory"
echo "=========================================="
