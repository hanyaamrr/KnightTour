import random
from typing import List, Tuple
from board.board import Board

Chromosome = List[int]

def chromosome_length(n: int) -> int:

    return n * n - 1


def random_chromosome(n: int) -> Chromosome:
    return [random.randrange(8) for _ in range(chromosome_length(n))]


def decode(chromosome: Chromosome, n: int, start: Tuple[int, int] = (0, 0)) -> Tuple[List[Tuple[int, int]], Board]:

    board = Board(n)
    r, c = start
    board.visit_square(r, c, 0)
    path = [(r, c)]

    for gene in chromosome:
        moves = board.get_valid_moves(r, c)
        if not moves:
            break
        r, c = moves[gene % len(moves)]
        board.visit_square(r, c, len(path))
        path.append((r, c))

    return path, board


def random_start(n: int) -> Tuple[int, int]:
    """
    On odd boards a tour only exists from squares where (row + col) is even,
    so only those are chosen there. On even boards any square works.
    """
    while True:
        r, c = random.randrange(n), random.randrange(n)
        if n % 2 == 0 or (r + c) % 2 == 0:
            return (r, c)



def initial_population(n: int, pop_size: int, seed: int = None) -> List[Chromosome]:
    if seed is not None:
        random.seed(seed)
    return [random_chromosome(n) for _ in range(pop_size)]



def fitness(chromosome: Chromosome, n: int, start: Tuple[int, int] = (0, 0)) -> float:
    path, _ = decode(chromosome, n, start)
    return len(path) / (n * n)


def is_full_tour(chromosome: Chromosome, n: int, start: Tuple[int, int] = (0, 0)) -> bool:
    path, _ = decode(chromosome, n, start)
    return len(path) == n * n


def evaluate_population(population: List[Chromosome], n: int,
                        start: Tuple[int, int] = (0, 0)) -> List[float]:
    return [fitness(ch, n, start) for ch in population]


def population_stats(fitnesses: List[float]) -> dict:
    return {
        "best": max(fitnesses),
        "avg": sum(fitnesses) / len(fitnesses),
        "worst": min(fitnesses),
    }



def validate_path(path: List[Tuple[int, int]], n: int) -> bool:

    if len(set(path)) != len(path):
        return False
    if any(not (0 <= r < n and 0 <= c < n) for r, c in path):
        return False
    for (r1, c1), (r2, c2) in zip(path, path[1:]):
        if (abs(r1 - r2), abs(c1 - c2)) not in ((1, 2), (2, 1)):
            return False
    return True


def run_tests() -> None:

    for n in (5, 6, 8):
        ch = random_chromosome(n)
        assert len(ch) == n * n - 1 and all(0 <= g < 8 for g in ch)


    pop = initial_population(8, 50, seed=1)
    assert len(pop) == 50 and all(len(c) == 63 for c in pop)

    for n in (5, 6, 8, 10):
        for ch in initial_population(n, 100, seed=2):
            path, board = decode(ch, n)

            assert 1 / (n * n) <= fitness(ch, n) <= 1.0
            assert validate_path(path, n)
            for k, (r, c) in enumerate(path):
                assert board.board[r][c] == k
            if len(path) < n * n:
                assert board.get_valid_moves(*path[-1]) == []


    b = Board(5)
    r, c = 0, 0
    for g in range(8):
        r2, c2 = b.get_valid_moves(r, c)[g % len(b.get_valid_moves(r, c))]
        assert (r2, c2) in b.get_valid_moves(r, c)


    tour5 = [(0,0),(2,1),(4,0),(3,2),(4,4),(2,3),(0,4),(1,2),(3,3),(4,1),
             (2,0),(0,1),(1,3),(3,4),(4,2),(3,0),(1,1),(0,3),(2,4),(4,3),
             (3,1),(1,0),(0,2),(1,4),(2,2)]
    assert validate_path(tour5, 5)
    b = Board(5)
    b.visit_square(0, 0, 0)
    chrom = []
    for k in range(1, len(tour5)):
        legal = b.get_valid_moves(*tour5[k - 1])
        chrom.append(legal.index(tour5[k]))
        b.visit_square(*tour5[k], k)
    assert fitness(chrom, 5) == 1.0 and is_full_tour(chrom, 5)
    assert decode(chrom, 5)[0] == tour5

  
    for n in (5, 6, 7, 8):
        for _ in range(200):
            r, c = random_start(n)
            assert 0 <= r < n and 0 <= c < n
            if n % 2 == 1:
                assert (r + c) % 2 == 0

  
    p, _ = decode([0, 1, 2, 3], 8, (3, 3))
    assert p[0] == (3, 3) and validate_path(p, 8)

    stats = population_stats(evaluate_population(initial_population(8, 30, seed=3), 8))
    assert stats["worst"] <= stats["avg"] <= stats["best"]
    print("All fitness tests passed.")



if __name__ == "__main__":
    run_tests()
    random.seed()
    n = int(input("\nEnter chessboard size n: "))
    start = random_start(n)
    print("Start square:", start)
    pop = initial_population(n, pop_size=20)
    fits = evaluate_population(pop, n, start)
    print("Population stats:", population_stats(fits))
    best = max(range(len(pop)), key=lambda i: fits[i])
    path, board = decode(pop[best], n, start)
    print(f"Best path covers {len(path)} of {n * n} squares:")
    board.display()