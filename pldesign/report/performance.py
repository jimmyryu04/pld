#!/usr/bin/env python3
#
# Copyright (c) 2025 Seoul National University
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.
#

"""Performance optimization utilities for report generation."""

import json
import hashlib
import pickle
from pathlib import Path
from functools import lru_cache
from typing import Dict, Any, Optional
import time


class ReportCache:
    """Cache manager for report generation."""

    def __init__(self, cache_dir: Optional[Path] = None):
        """Initialize cache manager.

        Args:
            cache_dir: Directory for cache storage. Uses temp dir if None.
        """
        if cache_dir is None:
            import tempfile
            self.cache_dir = Path(tempfile.gettempdir()) / 'pldesign_cache'
        else:
            self.cache_dir = Path(cache_dir)

        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.cache_index = self.cache_dir / 'index.json'
        self._load_index()

    def _load_index(self):
        """Load cache index from disk."""
        if self.cache_index.exists():
            with open(self.cache_index, 'r') as f:
                self.index = json.load(f)
        else:
            self.index = {}

    def _save_index(self):
        """Save cache index to disk."""
        with open(self.cache_index, 'w') as f:
            json.dump(self.index, f, indent=2)

    def get_cache_key(self, data: Dict[str, Any]) -> str:
        """Generate cache key from data.

        Args:
            data: Report data dictionary

        Returns:
            SHA256 hash of the data
        """
        # Create a stable string representation
        data_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(data_str.encode()).hexdigest()

    def get(self, key: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached data.

        Args:
            key: Cache key

        Returns:
            Cached data or None if not found
        """
        if key not in self.index:
            return None

        cache_file = self.cache_dir / f'{key}.pkl'
        if not cache_file.exists():
            # Remove stale index entry
            del self.index[key]
            self._save_index()
            return None

        # Check expiration (24 hours)
        if time.time() - self.index[key]['timestamp'] > 86400:
            cache_file.unlink()
            del self.index[key]
            self._save_index()
            return None

        with open(cache_file, 'rb') as f:
            return pickle.load(f)

    def set(self, key: str, data: Dict[str, Any]):
        """Store data in cache.

        Args:
            key: Cache key
            data: Data to cache
        """
        cache_file = self.cache_dir / f'{key}.pkl'

        with open(cache_file, 'wb') as f:
            pickle.dump(data, f, protocol=pickle.HIGHEST_PROTOCOL)

        self.index[key] = {
            'timestamp': time.time(),
            'size': cache_file.stat().st_size
        }
        self._save_index()

        # Clean old cache entries if cache is too large (>100MB)
        self._cleanup_if_needed()

    def _cleanup_if_needed(self):
        """Remove old cache entries if total size exceeds limit."""
        total_size = sum(info['size'] for info in self.index.values())

        if total_size > 100 * 1024 * 1024:  # 100MB limit
            # Sort by timestamp and remove oldest entries
            sorted_entries = sorted(
                self.index.items(),
                key=lambda x: x[1]['timestamp']
            )

            while total_size > 50 * 1024 * 1024 and sorted_entries:  # Reduce to 50MB
                key, info = sorted_entries.pop(0)
                cache_file = self.cache_dir / f'{key}.pkl'
                if cache_file.exists():
                    cache_file.unlink()
                del self.index[key]
                total_size -= info['size']

            self._save_index()


class PerformanceMonitor:
    """Monitor and log performance metrics."""

    def __init__(self):
        self.timings = {}
        self.memory_usage = {}

    def start_timer(self, name: str):
        """Start timing a section.

        Args:
            name: Section name
        """
        self.timings[name] = {'start': time.perf_counter()}

    def end_timer(self, name: str):
        """End timing a section.

        Args:
            name: Section name
        """
        if name in self.timings and 'start' in self.timings[name]:
            self.timings[name]['duration'] = (
                time.perf_counter() - self.timings[name]['start']
            )

    def get_report(self) -> Dict[str, Any]:
        """Get performance report.

        Returns:
            Dictionary with timing information
        """
        report = {}
        for name, timing in self.timings.items():
            if 'duration' in timing:
                report[name] = f"{timing['duration']:.3f}s"
        return report


@lru_cache(maxsize=128)
def cached_gc_calculation(sequence: str, window_size: int = 50) -> tuple:
    """Cached GC content calculation.

    Args:
        sequence: DNA sequence
        window_size: Window size for local GC content

    Returns:
        Tuple of (positions, gc_values)
    """
    import numpy as np

    sequence = sequence.upper()
    seq_array = np.array(list(sequence))

    # Vectorized GC counting
    is_gc = np.isin(seq_array, ['G', 'C'])

    positions = []
    gc_values = []

    for i in range(len(sequence) - window_size + 1):
        window_gc = is_gc[i:i + window_size]
        gc_percent = (np.sum(window_gc) / window_size) * 100
        positions.append(i + window_size // 2)
        gc_values.append(float(gc_percent))

    return positions, gc_values


def optimize_large_dataset(data: Dict[str, Any], threshold: int = 1000) -> Dict[str, Any]:
    """Optimize data for large datasets.

    Args:
        data: Report data
        threshold: Size threshold for optimization

    Returns:
        Optimized data
    """
    optimized = data.copy()

    # Downsample visualizations if too many points
    if 'results' in optimized and 'visualizations' in optimized['results']:
        viz = optimized['results']['visualizations']

        # Downsample GC content plot if needed
        if 'gc_local' in viz and len(viz['gc_local']['positions']) > threshold:
            step = len(viz['gc_local']['positions']) // threshold
            viz['gc_local']['positions'] = viz['gc_local']['positions'][::step]
            viz['gc_local']['values'] = viz['gc_local']['values'][::step]

        # Limit heatmap size
        if 'heatmap' in viz and 'data' in viz['heatmap']:
            if len(viz['heatmap']['data'][0]) > threshold:
                # Downsample heatmap columns
                step = len(viz['heatmap']['data'][0]) // threshold
                for i in range(len(viz['heatmap']['data'])):
                    viz['heatmap']['data'][i] = viz['heatmap']['data'][i][::step]

    return optimized


def parallel_metric_calculation(sequences: list, num_workers: int = 4) -> list:
    """Calculate metrics in parallel for multiple sequences.

    Args:
        sequences: List of sequences to analyze
        num_workers: Number of parallel workers

    Returns:
        List of metric results
    """
    from concurrent.futures import ThreadPoolExecutor
    from .metrics import calculate_sequence_statistics

    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        futures = [
            executor.submit(calculate_sequence_statistics, seq)
            for seq in sequences
        ]

        results = []
        for future in futures:
            try:
                results.append(future.result(timeout=10))
            except Exception as e:
                results.append({'error': str(e)})

    return results