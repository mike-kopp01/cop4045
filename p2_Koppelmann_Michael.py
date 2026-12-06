# Michael Koppelmann Z23649817

import itertools 
from functools import reduce

M = 2 ** 32
A = 22695477
C = 1

def rnd_gen(x0, n):
    x = x0 % M
    count = 0
    while n < 0 or count < n:
        x = (A * x + C) % M
        count += 1
        yield x

def gen_rndtup(m):
    rnd = rnd_gen(1, -1)
    while True:
        x = next(rnd) % m
        y = next(rnd) % m
        yield (min(x, y), max(x, y))

def part_b():
    result = itertools.islice(itertools.filterfalse(lambda t: t[0] + t[1] < 6, gen_rndtup(10)), 8)
    print("b) ", list(result))

def part_c():
    pairs = ((a % 101, b % 101) for a, b in zip(rnd_gen(1, -1), rnd_gen(2, -1)))
    ordered = (t for t in pairs if t[0] <= t[1])
    for _, t in zip(range(8), ordered):
        print(t, end=" ")
    print()

def part_d():
    nums = map(lambda x: x % 101, rnd_gen(1, -1))
    div13 = filter(lambda x: x % 13 == 0, nums)
    print("d) ", list(itertools.islice(div13, 10)))

def part_e():
    selected = itertools.islice(filter(lambda t : t[0] + t[1] >= 5, gen_rndtup(10)), 10)
    total = reduce(lambda s, t: tuple(map(lambda x, y: x + y, s, t)), selected)
    print("e) ", total)

def main():
    g = gen_rndtup(10)
    print("a) ", [next(g) for _ in range(8)])
    part_b()
    part_c()
    part_d()
    part_e()

if __name__ == "__main__":
    main()

