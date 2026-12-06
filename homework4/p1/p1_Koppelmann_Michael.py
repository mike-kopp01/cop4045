# Michael Koppelmann Z23649817

M = 2 ** 32
A = 22695477
C = 1

class RndSeq:
    def __init__(self, x0, n):
        self.x = x0 % M
        self.n = n
        self.count = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.n >= 0 and self.count >= self.n:
            raise StopIteration
        self.x = (A * self.x + C) % M
        self.count += 1
        return self.x

def rnd_gen(x0, n):
    x = x0 % M
    count = 0
    while n < 0 or count < n:
        x = (A * x + C) % M
        count += 1
        yield x

def main():
    print("RndSeq(2, 10): ", [i for i in RndSeq(2, 10)])
    print("rnd_gen(2, 10): ", [i for i in rnd_gen(2, 10)])

if __name__ == "__main__":
    main()
    
