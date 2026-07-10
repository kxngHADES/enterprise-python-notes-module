from memory_profiler import profile

@profile
def calc_sum():
    total = 0
    for i in range(100):
        total += i
    print(total)

if __name__ == '__main__':
    calc_sum()
