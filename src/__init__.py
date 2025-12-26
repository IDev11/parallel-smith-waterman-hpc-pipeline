"""
Package initialization for Smith-Waterman implementations.
"""

from .smith_waterman_sequential import SmithWatermanSequential
from .smith_waterman_parallel import SmithWatermanParallel, SmithWatermanParallelChunked
from .sequence_generator import DNASequenceGenerator

__version__ = "1.0.0"
__all__ = [
    'SmithWatermanSequential',
    'SmithWatermanParallel',
    'SmithWatermanParallelChunked',
    'DNASequenceGenerator'
]
