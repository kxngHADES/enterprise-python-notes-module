"""Sorting algorithms to benchmark."""
import random


def bubble_sort(arr: list) -> list:
    """Bubble sort — O(n²)."""
    n = len(arr)
    a = arr.copy()
    for i in range(n):
        for j in range(0, n - i - 1):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a


def builtin_sort(arr: list) -> list:
    """Python built-in sort — O(n log n)."""
    return sorted(arr)


def prepare_data(size: int = 1000) -> list:
    """Generate a shuffled list of integers."""
    data = list(range(size))
    random.shuffle(data)
    return data
