# Smith-Waterman Parallel Algorithm

Implementation and benchmarking of parallel Smith-Waterman algorithm for DNA sequence alignment using Python multiprocessing.

## 🧬 Project Overview

This project implements and compares sequential and parallel versions of the Smith-Waterman algorithm, a dynamic programming approach for local sequence alignment. The implementation demonstrates where parallelization provides real speedup and where overhead dominates.

## 📚 Key Features

- **Sequential Implementation**: Classic Smith-Waterman with traceback
- **Parallel Anti-Diagonal**: Parallelizes computation along anti-diagonals
- **Batch Processing**: Efficient parallel processing of multiple sequence pairs
- **Comprehensive Benchmarking**: Performance analysis with varying sequence sizes
- **HPC Integration**: Snakemake workflow for HPC cluster execution
- **Overhead Analysis**: Detailed study of parallelization costs vs benefits

## 🎓 Academic Context

This project was developed as part of the **Architecture et Calcul Parallèle (ACP)** course at:
- **University**: University of Science and Technology Houari Boumediene (USTHB)
- **Faculty**: Faculty of Artificial Intelligence and Data Science
- **Speciality**: Bioinformatics
- **Author**: Abdeldjallil Lamara
- **Academic Year**: 2025-2026

## 🚀 Quick Start

### Prerequisites

```bash
# Python 3.9+
python --version

# Required packages
pip install -r requirements.txt
```

### Local Execution

```bash
# Generate test sequences
cd src
python generate_large_datasets.py

# Run benchmarks
python ../hpc/benchmark_hpc.py
python ../hpc/batch_benchmark_hpc.py
```

### HPC Cluster Execution

See [HPC_SETUP_GUIDE.md](HPC_SETUP_GUIDE.md) for detailed instructions on running on Ibn Badis HPC cluster.

```bash
# Quick start for HPC
sbatch submit_snakemake.sh
```

## 📊 Key Results

### Speedup Analysis

- **Single Alignment**: Limited speedup (0.05x-1.2x) due to data dependencies and overhead
- **Batch Processing**: Real speedup (2-2.6x) on multiple independent alignments
- **Efficiency**: 25-31% parallel efficiency on 8 cores for batch processing

### When to Use Parallel Version

✅ **Use parallel for**:
- Multiple independent sequence alignments
- Batch processing of alignment pairs
- Sequences > 1000 bp with many pairs

❌ **Avoid parallel for**:
- Single small sequences (< 500 bp)
- Few alignment pairs
- When overhead > computation time

## 🏗️ Project Structure

```
smith-waterman-parallel/
├── src/                          # Core implementations
│   ├── smith_waterman_sequential.py
│   ├── smith_waterman_parallel.py
│   ├── smith_waterman_parallel_optimized.py
│   ├── sequence_generator.py
│   └── generate_large_datasets.py
├── hpc/                          # HPC-optimized scripts
│   ├── benchmark_hpc.py
│   ├── batch_benchmark_hpc.py
│   └── overhead_analysis_hpc.py
├── tests/                        # Unit tests
│   └── test_smith_waterman.py
├── Snakefile                     # Workflow definition
├── cluster_config.yaml           # HPC resource configuration
├── submit_snakemake.sh          # SLURM submission script
├── requirements.txt              # Python dependencies
└── HPC_SETUP_GUIDE.md           # HPC cluster setup guide
```

## 🧪 Algorithm Details

### Smith-Waterman Algorithm

The Smith-Waterman algorithm uses dynamic programming to find optimal local alignments:

```
H(i,j) = max {
    0,
    H(i-1,j-1) + s(ai, bj),  # Match/mismatch
    H(i-1,j) + gap,           # Deletion
    H(i,j-1) + gap            # Insertion
}
```

**Scoring parameters**:
- Match: +2
- Mismatch: -1
- Gap penalty: -1

### Parallelization Strategy

**Anti-Diagonal Approach**: Cells along anti-diagonals can be computed in parallel since they don't depend on each other.

**Challenges**:
- Strong data dependencies between diagonals
- High synchronization overhead
- Limited parallelism for small sequences

**Solution**: Batch processing - parallelize across multiple independent alignment pairs instead of within a single alignment.

## 📈 Benchmarking

### Test Configurations

The project includes comprehensive benchmarks with:
- Sequence lengths: 100bp to 50,000bp
- Multiple test pairs per configuration
- Sequential vs parallel comparisons
- Overhead measurements

### Running Benchmarks

```bash
# Local benchmarks (small scale)
python src/benchmark.py
python src/batch_benchmark.py

# HPC benchmarks (large scale)
cd hpc
python benchmark_hpc.py
python batch_benchmark_hpc.py
```

## 🔬 Profiling

The project includes detailed profiling to identify bottlenecks:

```bash
python src/profiling_analysis.py
```

Key findings:
- 81.8% of time in matrix filling
- Traceback: minimal overhead (~1%)
- Max theoretical speedup: 7.94x (Amdahl's Law with 8 cores)

## 🖥️ HPC Deployment

### Snakemake Workflow

The project uses Snakemake for reproducible HPC execution:

1. **Sequence Generation**: Creates large test datasets
2. **Profiling**: Identifies bottlenecks
3. **Benchmarks**: Tests performance at scale
4. **Analysis**: Evaluates speedup and efficiency

### Resource Requirements

| Task | CPUs | Memory | Time |
|------|------|--------|------|
| Sequence Generation | 1 | 4 GB | 20 min |
| Profiling | 1 | 2 GB | 10 min |
| Benchmarks | 8 | 8 GB | 60 min |

## 📝 Dependencies

```
numpy>=1.21.0
matplotlib>=3.5.0
snakemake>=7.0.0 (for HPC workflow)
pytest>=7.0.0 (for testing)
```

## 🧪 Testing

Run unit tests to verify correctness:

```bash
python -m pytest tests/ -v
```

Tests verify:
- Correctness of alignment scores
- Consistency between sequential and parallel versions
- Edge cases and boundary conditions

## 📖 Documentation

- **[HPC_SETUP_GUIDE.md](HPC_SETUP_GUIDE.md)**: Complete guide for HPC cluster deployment
- **[hpc/README.md](hpc/README.md)**: HPC scripts documentation
- **Code Comments**: Detailed inline documentation

## 🤝 Contributing

This is an academic project, but suggestions and improvements are welcome:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is available under the MIT License. See LICENSE file for details.

## 📧 Contact

**Abdeldjallil Lamara**
- University: USTHB
- Faculty: Artificial Intelligence and Data Science
- Speciality: Bioinformatics

## 🙏 Acknowledgments

- **Professor M. Mehdi** - Course instructor
- **USTHB** - University of Science and Technology Houari Boumediene
- **CERIST** - Ibn Badis HPC Cluster access

## 📚 References

1. Smith, T.F., Waterman, M.S. (1981). "Identification of common molecular subsequences". Journal of Molecular Biology, 147(1):195-197.
2. Amdahl, G.M. (1967). "Validity of the single processor approach to achieving large scale computing capabilities". AFIPS Conference Proceedings, 30:483-485.

## 🔗 Related Resources

- [Smith-Waterman Algorithm - Wikipedia](https://en.wikipedia.org/wiki/Smith%E2%80%93Waterman_algorithm)
- [Python Multiprocessing Documentation](https://docs.python.org/3/library/multiprocessing.html)
- [Snakemake Documentation](https://snakemake.readthedocs.io/)

---

**Academic Year**: 2025-2026 | **Course**: Architecture et Calcul Parallèle (ACP)
