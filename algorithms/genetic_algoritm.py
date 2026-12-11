import random
from typing import List, Tuple
from board.board import Board
from collections import deque



KNIGHT_MOVES = [
    (-2, -1), (-2, 1),
    (-1, -2), (-1, 2),
    (1, -2),  (1, 2),
    (2, -1),  (2, 1)
]

STAGNATION_LIMIT = 200

def remaining_connectivity(path, n):
    visited = set(path)

    unvisited = {
        (r, c)
        for r in range(n)
        for c in range(n)
        if (r, c) not in visited
    }

    if not unvisited:
        return 1.0

    components = 0

    while unvisited:
        components += 1

        start = next(iter(unvisited))
        queue = deque([start])
        unvisited.remove(start)

        while queue:
            r, c = queue.popleft()

            for dr, dc in KNIGHT_MOVES:
                neighbor = (r + dr, c + dc)

                if neighbor in unvisited:
                    unvisited.remove(neighbor)
                    queue.append(neighbor)

    return 1.0 / components


    
def endpoint_distance(
    path: List[Tuple[int, int]],
    n: int
) -> int:
    """
    Find the shortest knight-move distance from the current endpoint
    to any unvisited square, using the full board graph.

    Note: this is only a tie-breaker. The BFS may pass through already
    visited squares, so this distance does not guarantee that the path
    can legally continue from its endpoint.
    """
    visited = set(path)
    unvisited = {
        (r, c)
        for r in range(n)
        for c in range(n)
        if (r, c) not in visited
    }

    if not unvisited:
        return 0

    start = path[-1]
    queue = deque([(start, 0)])
    seen = {start}

    while queue:
        (r, c), distance = queue.popleft()

        if (r, c) in unvisited:
            return distance

        for dr, dc in KNIGHT_MOVES:
            nr, nc = r + dr, c + dc
            neighbor = (nr, nc)

            if 0 <= nr < n and 0 <= nc < n and neighbor not in seen:
                seen.add(neighbor)
                queue.append((neighbor, distance + 1))

    # A knight graph on a normal board may have disconnected special
    # cases for tiny board sizes. Return a large distance if unreachable.
    return n * n

Chromosome = List[int]

def chromosome_length(n: int) -> int:

    return n * n - 1


def random_chromosome(n: int, rng: random.Random) -> Chromosome:
    return [rng.randrange(8) for _ in range(chromosome_length(n))]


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
    rng = random.Random(seed)
    return [random_chromosome(n, rng) for _ in range(pop_size)]

# def fitness(chromosome: Chromosome, n: int, start: Tuple[int, int] = (0, 0)) -> float:
#     path, _ = decode(chromosome, n, start)
#     return len(path) / (n * n)

def fitness(
    chromosome: Chromosome,
    n: int,
    start: Tuple[int, int] = (0, 0)
) -> float:

    path, _ = decode(chromosome, n, start)

    total_squares = n * n
    visited_squares = len(path)

    # A complete Knight's Tour
    if visited_squares == total_squares:
        return 1.0

    coverage = visited_squares / total_squares

    connectivity = remaining_connectivity(path, n)

    # Coverage remains the dominant component.
    fitness_score = coverage + (
        0.5 / total_squares
    ) * connectivity

    return fitness_score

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
        ch = random_chromosome(n, random.Random(1))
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

def  tournament_selection(
        population: List[Chromosome], 
        fitnesses: List[float], 
        tournament_size: int = 3
) -> Chromosome:

    if tournament_size < 1 or tournament_size > len(population):
        raise ValueError("Invalid tournament size.")
    
    selected_indices = random.sample(
        range(len(population)), 
        tournament_size
    )

    winner_index = max(
        selected_indices, 
        key=lambda i: fitnesses[i]
    )

    return population[winner_index]

def single_point_crossover(
        parent1: Chromosome,
        parent2: Chromosome,
        crossover_rate: float = 0.8
    ) -> Tuple[Chromosome, Chromosome]:

    if len(parent1) != len(parent2):
        raise ValueError("Parents must be of the same length.")

    if len(parent1) < 2:
        raise ValueError("chromosomes must contain at least 2 genes.")

    if random.random() > crossover_rate:
        return parent1.copy(), parent2.copy()

    point = random.randint(1, len(parent1) - 1)

    child1 = parent1[:point] + parent2[point:]
    child2 = parent2[:point] + parent1[point:]

    return child1, child2



def mutate(
        chromosome: Chromosome,
        mutation_rate: float = 0.05
    ) -> Chromosome:

    if not 0 <= mutation_rate <= 1:
        raise ValueError("Mutation rate must be between 0 and 1.")

    mutated = chromosome.copy()

    for i in range(len(mutated)):
        if random.random() < mutation_rate:
            mutated[i] = random.randrange(0, 8)

    return mutated

def select_elites(population, fitnesses, elite_size = 1):

    if len(population) != len(fitnesses):
        raise ValueError("Population and fitnesses must have equal lengths.")

    if not 1 <= elite_size <= len(population):
        raise ValueError("Invalid elite size.")

    sorted_indices = sorted(
        range(len(population)),
        key=lambda i: fitnesses[i], 
        reverse=True
    )

    return [
        population[i].copy() 
        for i in sorted_indices[:elite_size]
    ]

def create_next_generation(
        population,
        fitnesses,
        population_size,
        elite_size,
        mutation_rate
):
    new_population = select_elites(
        population, 
        fitnesses, 
        elite_size
    )

    while len(new_population) < population_size:
        parent1 = tournament_selection(population, fitnesses)
        parent2 = tournament_selection(population, fitnesses)

        child1, child2 = single_point_crossover(
            parent1, 
            parent2,
            crossover_rate=0.8
        )

        child1 = mutate(child1, mutation_rate)
        child2 = mutate(child2, mutation_rate)

        new_population.append(child1)
        if len(new_population) < population_size:
            new_population.append(child2)

    return new_population

def restart_population(
        population,
        fitnesses,
        n,
        population_size,
        elite_size,
        best_chromosome
):
    elites = select_elites(
        population,
        fitnesses,
        elite_size
    )

    if best_chromosome not in elites:
        elites[-1] = best_chromosome.copy()

    new_population = elites.copy()

    rng = random.Random(random.getrandbits(64))

    while len(new_population) < population_size:
        new_population.append(random_chromosome(n, rng))

    return new_population

def should_terminate(best_fitness, generation, max_generations):
    return generation >= max_generations or best_fitness >= 1.0

def get_user_ga_parameters():
    print("\n========== Genetic Algorithm Settings ==========")

    while True:
        try:
            population_size = int(input("Enter population size: "))
            if population_size <= 0:
                print("Population size must be greater than 0.")
                continue

            elite_size = int(input("Enter elite size: "))
            if elite_size < 1 or elite_size >= population_size:
                print("Elite size must be at least 1 and smaller than population size.")
                continue

            mutation_rate = float(input("Enter mutation rate (0-1): "))
            if not 0 <= mutation_rate <= 1:
                print("Mutation rate must be between 0 and 1.")
                continue

            max_generations = int(input("Enter maximum generations: "))
            if max_generations <= 0:
                print("Maximum generations must be greater than 0.")
                continue

            return {
                "population_size": population_size,
                "elite_size": elite_size,
                "mutation_rate": mutation_rate,
                "max_generations": max_generations
            }

        except ValueError:
            print("Invalid input! Please enter a valid number.")

def main():
    run_tests()

    n = int(input("\nEnter chessboard size n: "))

    params = get_user_ga_parameters()

    population_size = params["population_size"]
    elite_size = params["elite_size"]
    mutation_rate = params["mutation_rate"]
    max_generations = params["max_generations"]

    # random.seed(42)

    start = random_start(n)
    # start = (0, 0)

    print("Start square:", start)
    print("\nStagnation threshold:", STAGNATION_LIMIT)

    population = initial_population(n, population_size)
    # population = initial_population(
    # n,
    # population_size,
    # seed=42
    # )

    best_chromosome = None
    best_fitness = 0.0
    generation = 1

    last_improvement_generation = 1
    restart_count = 0

    while True:
        fitnesses = evaluate_population(population, n, start)
        best_index = max(
            range(len(population)),
            key=lambda i: fitnesses[i]
        )

        current_best_fitness = fitnesses[best_index]

        if current_best_fitness > best_fitness:
            best_fitness = current_best_fitness
            best_chromosome = population[best_index].copy()

            last_improvement_generation = generation

        print(
            f"Generation {generation}: "
            f"{population_stats(fitnesses)}"
        )

        if should_terminate(
            best_fitness, 
            generation, 
            max_generations
        ):
            break

        generations_without_improvement = (
            generation - last_improvement_generation
        )

        if generations_without_improvement >= STAGNATION_LIMIT:

            print("\n========== STAGNATION DETECTED ==========")

            print(
                f"No improvement for "
                f"{generations_without_improvement} genertations."
            )

            print("Restarting population...")

            population = restart_population(
                population=population,
                fitnesses=fitnesses,
                n=n,
                population_size=population_size,
                elite_size=elite_size,
                best_chromosome=best_chromosome
            )

            restart_count += 1

            print("Population restart:", restart_count)
            print("Best fitness preserved:", best_fitness)

            last_improvement_generation = generation

        else:

            population = create_next_generation(
                        population = population, 
                        fitnesses = fitnesses, 
                        population_size = population_size, 
                        elite_size = elite_size, 
                        mutation_rate = mutation_rate
                    )
            
        generation += 1

    print("\n========== EVOLUTION FINISHED ==========")

    print("Generations:", generation)
    print("Best fitness:", best_fitness)

    print("Population restarts:", restart_count)

    path, board = decode(best_chromosome, n, start)

    print(f"Best path covers {len(path)} of {n * n} squares:")
    board.display()

    if best_fitness == 1.0:
        print("A full knight's tour was found!")
    else:
        print("No complete knight's tour was found.")

if __name__ == "__main__":
    main()