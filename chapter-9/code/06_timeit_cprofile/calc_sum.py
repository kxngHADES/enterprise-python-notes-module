import timeit

def calc_sum():
    total = 0
    for i in range(100):
        total += i
    return total

if __name__ == '__main__':
    setup = "from __main__ import calc_sum"
    result = timeit.timeit("calc_sum()", setup=setup)
    print(f"Total time: {result} seconds")
