import timeit

def approach_a():
    return [i * 2 for i in range(1000)]

def approach_b():
    result = []
    for i in range(1000):
        result.append(i * 2)
    return result

setup = "from __main__ import approach_a, approach_b"
t_a = timeit.timeit("approach_a()", setup=setup, number=100000)
t_b = timeit.timeit("approach_b()", setup=setup, number=100000)
print(f"List comprehension: {t_a:.3f}s")
print(f"For loop:          {t_b:.3f}s")
print(f"Speedup:           {t_b/t_a:.1f}x")
