"""
Benchmark sorting algorithms with pytest-benchmark.

Run with:
    pip install pytest pytest-benchmark
    pytest test_sort_benchmark.py -v
"""
import hashlib
import pytest
from sort_algorithms import bubble_sort, builtin_sort, prepare_data


class TestSortBenchmarks:
    """Compare bubble sort vs built-in sort performance."""

    def test_bubble_sort_small(self, benchmark):
        """Benchmark bubble sort on 100 items."""
        data = prepare_data(100)
        result = benchmark(bubble_sort, data)
        assert result == list(range(100))

    def test_builtin_sort_small(self, benchmark):
        """Benchmark built-in sort on 100 items."""
        data = prepare_data(100)
        result = benchmark(builtin_sort, data)
        assert result == list(range(100))

    def test_bubble_sort_medium(self, benchmark):
        """Benchmark bubble sort on 500 items."""
        data = prepare_data(500)
        result = benchmark(bubble_sort, data)
        assert result == list(range(500))

    def test_builtin_sort_medium(self, benchmark):
        """Benchmark built-in sort on 500 items."""
        data = prepare_data(500)
        result = benchmark(builtin_sort, data)
        assert result == list(range(500))

    def test_builtin_sort_large(self, benchmark):
        """Benchmark built-in sort on 10,000 items."""
        data = prepare_data(10_000)
        result = benchmark(builtin_sort, data)
        assert result == list(range(10_000))


class TestHashBenchmarks:
    """Compare different hash algorithms."""

    @pytest.mark.parametrize('hash_func,name', [
        (hashlib.md5, 'md5'),
        (hashlib.sha1, 'sha1'),
        (hashlib.sha256, 'sha256'),
        (hashlib.blake2b, 'blake2b'),
    ])
    def test_hash_speed(self, benchmark, hash_func, name):
        """Benchmark different hash algorithms on 1KB of data."""
        data = b'Hello, Benchmark!' * 64  # ~1KB
        result = benchmark(hash_func, data)
        assert result is not None
        assert len(result.digest()) in (16, 20, 32, 64)


class TestPedanticBenchmark:
    """Demonstrate benchmark.pedantic() for finer control."""

    def test_builtin_sort_pedantic(self, benchmark):
        """Use pedantic for more stable measurements."""
        data = prepare_data(1000)
        result = benchmark.pedantic(
            builtin_sort,
            args=(data,),
            iterations=100,
            rounds=5,
        )
        assert result == list(range(1000))
