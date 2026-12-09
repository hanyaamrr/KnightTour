from typing import Dict, List, Tuple

from algorithms.genetic_algoritm import (
    Chromosome,
    decode,
    initial_population,
    mutate,
    random_chromosome,
    select_elites,
    should_terminate,
    single_point_crossover,
    tournament_selection,
)
from board.board import Board
import random


def get_ma_parameters(n: int) -> Dict[str, float]:
    """Return tuned Memetic Algorithm hyperparameters for board size n."""
    if n <= 6:
        return {
            "population_size": 20,
            "elite_size": 2,
            "mutation_rate": 0.05,
            "max_generations": 200,
            "ls_steps": 15,
            "ls_window": 5,
            "stagnation_limit": 20,
        }
    elif n <= 8:
        return {
            "population_size": 35,
            "elite_size": 3,
            "mutation_rate": 0.05,
            "max_generations": 400,
            "ls_steps": 20,
            "ls_window": 6,
            "stagnation_limit": 25,
        }
    else:
        return {
            "population_size": 50,
            "elite_size": 4,
            "mutation_rate": 0.05,
            "max_generations": 500,
            "ls_steps": 25,
            "ls_window": 6,
            "stagnation_limit": 30,
        }


def ma_fitness(path: List[Tuple[int, int]], board: Board, n: int) -> float:
    """
    Compute fitness with a small connectivity tie-breaker for partial tours.

    Full tours always return 1.0. Partial tours receive len(path) / (n * n)
    plus a bounded tie-breaker (< 0.5 / (n * n)) penalizing stranded unvisited
    squares that have 0 unvisited knight neighbors.
    """
    total = n * n
    if len(path) == total:
        return 1.0

    dead_squares = 0
    for r in range(n):
        row_vals = board.board[r]
        for c in range(n):
            if row_vals[c] == -1 and not board.get_valid_moves(r, c):
                dead_squares += 1

    connectivity_score = 1.0 - (dead_squares / total)
    return (len(path) / total) + connectivity_score * (0.5 / total)


def _warnsdorff_suffix_repair(
    chromosome: Chromosome,
    path: List[Tuple[int, int]],
    board: Board,
    n: int,
    rng,
) -> Tuple[Chromosome, List[Tuple[int, int]]]:
    """
    Rewind k steps from the dead end and greedily extend using Warnsdorff's rule.

    Tries a spread of rewind depths (both shallow and deeper) so it can fix both
    local tail dead ends and earlier stranded squares, updating chromosome genes
    to match the chosen move indices. Returns the best (chromosome, path) found.
    """
    best_chrom = chromosome
    best_path = path
    target_len = n * n
    max_k = len(path) - 1
    if max_k < 1:
        return best_chrom, best_path

    raw_depths = [1, 2, 4, 8, max(1, len(path) // 4), max(1, len(path) // 2)]
    rewind_depths = sorted({k for k in raw_depths if 1 <= k <= max_k})

    cand_chrom = chromosome.copy()
    undone: List[Tuple[int, int]] = []
    cur_path = path.copy()
    cur_k = 0

    for target_k in rewind_depths:
        while cur_k < target_k:
            removed = cur_path.pop()
            board.undo_visit(*removed)
            undone.append(removed)
            cur_k += 1

        r, c = cur_path[-1]
        added: List[Tuple[int, int]] = []
        edited_genes: List[Tuple[int, int]] = []

        while len(cur_path) + len(added) < target_len:
            moves = board.get_valid_moves(r, c)
            if not moves:
                break

            min_deg = 9
            best_indices: List[int] = []
            for idx, (nr, nc) in enumerate(moves):
                deg = len(board.get_valid_moves(nr, nc))
                if deg < min_deg:
                    min_deg = deg
                    best_indices = [idx]
                elif deg == min_deg:
                    best_indices.append(idx)

            chosen_idx = rng.choice(best_indices)
            gene_idx = len(cur_path) + len(added) - 1
            if gene_idx < len(cand_chrom):
                edited_genes.append((gene_idx, cand_chrom[gene_idx]))
                cand_chrom[gene_idx] = chosen_idx

            r, c = moves[chosen_idx]
            board.visit_square(r, c, len(cur_path) + len(added))
            added.append((r, c))

        new_len = len(cur_path) + len(added)
        if new_len > len(best_path):
            best_path = cur_path + added
            best_chrom = cand_chrom.copy()
            if new_len == target_len:
                return best_chrom, best_path

        for sr, sc in added:
            board.undo_visit(sr, sc)
        for gene_idx, old_val in edited_genes:
            cand_chrom[gene_idx] = old_val

    for sr, sc in reversed(undone):
        board.visit_square(sr, sc, len(cur_path))
        cur_path.append((sr, sc))

    if best_path is not path:
        board.reset_board()
        for step, (sr, sc) in enumerate(best_path):
            board.visit_square(sr, sc, step)

    return best_chrom, best_path


def local_search(
    chromosome: Chromosome,
    n: int,
    start: Tuple[int, int] = (0, 0),
    max_steps: int = 20,
    window: int = 5,
    rng=None,
) -> Tuple[Chromosome, float]:
    """
    Improve a chromosome using 1-opt hill climbing followed by Warnsdorff repair.

    Phase 1: Incremental first-improvement 1-opt hill climbing near the dead end.
    Phase 2: If still incomplete, Warnsdorff-guided suffix repair.
    Returns (chromosome, fitness).
    """
    if rng is None:
        rng = random

    current = chromosome.copy()
    path, board = decode(current, n, start)
    current_len = len(path)

    if current_len == n * n:
        return current, 1.0

    for _ in range(max_steps):
        if current_len < 2:
            break

        improved = False
        end_idx = min(current_len - 2, len(current) - 1)
        start_idx = max(0, end_idx - window + 1)

        for idx in range(end_idx, start_idx - 1, -1):
            board.undo_visit(*path[idx + 1])
            r, c = path[idx]
            moves = board.get_valid_moves(r, c)
            num_moves = len(moves)
            if num_moves <= 1:
                continue

            original_gene = current[idx]
            orig_rem = original_gene % num_moves
            seen_rems = {orig_rem}

            for val in range(num_moves):
                if val in seen_rems:
                    continue
                seen_rems.add(val)

                current[idx] = val
                nr, nc = moves[val]
                board.visit_square(nr, nc, idx + 1)
                added = [(nr, nc)]

                for g_idx in range(idx + 1, len(current)):
                    next_moves = board.get_valid_moves(nr, nc)
                    if not next_moves:
                        break
                    nr, nc = next_moves[current[g_idx] % len(next_moves)]
                    board.visit_square(nr, nc, idx + 1 + len(added))
                    added.append((nr, nc))

                new_len = idx + 1 + len(added)
                if new_len > current_len:
                    path = path[: idx + 1] + added
                    current_len = new_len
                    improved = True
                    if current_len == n * n:
                        return current, 1.0
                    break

                for sr, sc in added:
                    board.undo_visit(sr, sc)

            if improved:
                break
            current[idx] = original_gene

        if not improved:
            for k in range(start_idx + 1, end_idx + 2):
                board.visit_square(*path[k], k)
            break

    # Phase 2: Warnsdorff-guided suffix repair if hill climbing didn't finish the tour
    if len(path) < n * n:
        current, path = _warnsdorff_suffix_repair(current, path, board, n, rng)

    return current, ma_fitness(path, board, n)


def solve_knights_tour_ma(board: Board, start_row: int, start_col: int) -> bool:
    """Solve the Knight's Tour using a Memetic Algorithm (GA + Hill Climbing)."""
    n = board.n
    start = (start_row, start_col)
    params = get_ma_parameters(n)

    population_size = int(params["population_size"])
    elite_size = int(params["elite_size"])
    mutation_rate = float(params["mutation_rate"])
    max_generations = int(params["max_generations"])
    ls_steps = int(params["ls_steps"])
    ls_window = int(params["ls_window"])
    stagnation_limit = int(params["stagnation_limit"])

    rng = random
    raw_pop = initial_population(n, population_size)
    evaluated = [
        local_search(ch, n, start, max_steps=ls_steps, window=ls_window, rng=rng)
        for ch in raw_pop
    ]
    population = [ch for ch, _ in evaluated]
    fitnesses = [fit for _, fit in evaluated]

    best_chromosome = population[0].copy()
    best_fitness = 0.0
    generation = 0
    stagnation_count = 0

    while not should_terminate(best_fitness, generation, max_generations):
        gen_best_idx = max(range(len(population)), key=lambda i: fitnesses[i])
        if fitnesses[gen_best_idx] > best_fitness:
            best_fitness = fitnesses[gen_best_idx]
            best_chromosome = population[gen_best_idx].copy()
            stagnation_count = 0
        else:
            stagnation_count += 1

        if best_fitness >= 1.0:
            path, _ = decode(best_chromosome, n, start)
            for step, (r, c) in enumerate(path):
                board.visit_square(r, c, step)
            return True

        if stagnation_count >= stagnation_limit:
            elites = select_elites(population, fitnesses, min(elite_size, 2))
            elite_fits = [
                ma_fitness(*decode(el, n, start), n) for el in elites
            ]
            new_population = elites
            new_fitnesses = elite_fits
            seen = {tuple(el) for el in new_population}

            while len(new_population) < population_size:
                fresh = random_chromosome(n, rng)
                fresh, fresh_fit = local_search(
                    fresh, n, start, max_steps=ls_steps, window=ls_window, rng=rng
                )
                key = tuple(fresh)
                if key not in seen:
                    seen.add(key)
                    new_population.append(fresh)
                    new_fitnesses.append(fresh_fit)

            population = new_population
            fitnesses = new_fitnesses
            stagnation_count = 0
            generation += 1
            continue

        elites = select_elites(population, fitnesses, elite_size)
        elite_indices = sorted(
            range(len(population)), key=lambda i: fitnesses[i], reverse=True
        )[:elite_size]
        new_population = elites
        new_fitnesses = [fitnesses[i] for i in elite_indices]
        seen = {tuple(el) for el in new_population}

        while len(new_population) < population_size:
            parent1 = tournament_selection(population, fitnesses)
            parent2 = tournament_selection(population, fitnesses)

            child1, child2 = single_point_crossover(
                parent1, parent2, crossover_rate=0.8
            )

            for child in (child1, child2):
                if len(new_population) >= population_size:
                    break
                child = mutate(child, mutation_rate)
                child, child_fit = local_search(
                    child, n, start, max_steps=ls_steps, window=ls_window, rng=rng
                )
                if tuple(child) in seen:
                    child = mutate(child, min(0.3, mutation_rate * 4))
                    child, child_fit = local_search(
                        child, n, start, max_steps=ls_steps, window=ls_window, rng=rng
                    )
                seen.add(tuple(child))
                new_population.append(child)
                new_fitnesses.append(child_fit)

        population = new_population
        fitnesses = new_fitnesses
        generation += 1

    return False
