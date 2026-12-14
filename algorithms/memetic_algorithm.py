import random
from typing import Dict, List, Optional, Tuple

from algorithms.genetic_algorithm import (
    Chromosome,
    decode,
    initial_population,
    mutate,
    population_stats,
    random_chromosome,
    select_elites,
    should_terminate,
    single_point_crossover,
    tournament_selection,
)
from board.board import Board


def get_ma_parameters(n: int) -> Dict[str, float]:
    """Return default tuned Memetic Algorithm hyperparameters for board size n."""
    # Smaller populations & generation caps than pure GA because local_search
    # refines every individual each generation.
    if n <= 6:
        return {
            "population_size": 20,
            "elite_size": 2,
            "mutation_rate": 0.05,
            "crossover_rate": 0.8,
            "max_generations": 200,
            "ls_steps": 15,         # Max 1-opt hill-climbing iterations per individual
            "ls_window": 5,         # How many moves back from the dead end to tweak
            "stagnation_limit": 20, # Generations without improvement before restart
        }
    elif n <= 8:
        return {
            "population_size": 35,
            "elite_size": 3,
            "mutation_rate": 0.05,
            "crossover_rate": 0.8,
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
            "crossover_rate": 0.8,
            "max_generations": 500,
            "ls_steps": 25,
            "ls_window": 6,
            "stagnation_limit": 30,
        }


def get_user_ma_parameters() -> Dict[str, float]:
    """Prompt the user for Memetic Algorithm parameters with input validation."""
    print("\n========== Memetic Algorithm Settings ==========")

    # Loop until all inputs are valid numbers within their required ranges.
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

            crossover_rate = float(input("Enter crossover rate (0-1): "))
            if not 0 <= crossover_rate <= 1:
                print("Crossover rate must be between 0 and 1.")
                continue

            max_generations = int(input("Enter maximum generations: "))
            if max_generations <= 0:
                print("Maximum generations must be greater than 0.")
                continue

            stagnation_limit = int(input("Enter stagnation limit: "))
            if stagnation_limit <= 0:
                print("Stagnation limit must be greater than 0.")
                continue

            ls_steps = int(input("Enter local search steps (1-opt iterations): "))
            if ls_steps <= 0:
                print("Local search steps must be greater than 0.")
                continue

            ls_window = int(input("Enter local search window size: "))
            if ls_window <= 0:
                print("Local search window size must be greater than 0.")
                continue

            return {
                "population_size": population_size,
                "elite_size": elite_size,
                "mutation_rate": mutation_rate,
                "crossover_rate": crossover_rate,
                "max_generations": max_generations,
                "stagnation_limit": stagnation_limit,
                "ls_steps": ls_steps,
                "ls_window": ls_window,
            }

        except ValueError:
            print("Invalid input! Please enter a valid number.")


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

    # Count unvisited (-1) squares that have no valid knight moves left (stranded).
    dead_squares = 0
    for r in range(n):
        row_vals = board.board[r]
        for c in range(n):
            if row_vals[c] == -1 and not board.get_valid_moves(r, c):
                dead_squares += 1

    # Normalize to [0.0, 1.0] where 1.0 means zero stranded squares.
    connectivity_score = 1.0 - (dead_squares / total)
    # Scale bonus by (0.5 / total) so it is always smaller than 1 step (1 / total);
    # a longer path therefore always beats a shorter path, and fitness stays < 1.0.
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
    max_k = len(path) - 1  # Never undo the starting square at path[0]
    if max_k < 1:
        return best_chrom, best_path

    # Test both small rewinds (tail fixes) and larger rewinds (early stranded squares).
    raw_depths = [1, 2, 4, 8, max(1, len(path) // 4), max(1, len(path) // 2)]
    # Set comprehension {...} deduplicates depths, then sorted() orders ascending.
    rewind_depths = sorted({k for k in raw_depths if 1 <= k <= max_k})

    cand_chrom = chromosome.copy()
    undone: List[Tuple[int, int]] = []  # Stack of popped squares to restore later
    cur_path = path.copy()
    cur_k = 0  # How many steps have been rewound so far

    for target_k in rewind_depths:
        # Incrementally rewind from cur_k up to target_k without re-decoding from 0.
        while cur_k < target_k:
            removed = cur_path.pop()
            board.undo_visit(*removed)  # *removed unpacks (row, col) into two args
            undone.append(removed)
            cur_k += 1

        r, c = cur_path[-1]  # Knight's current position at the rewound tip
        added: List[Tuple[int, int]] = []
        edited_genes: List[Tuple[int, int]] = []  # (gene_index, old_value) for rollback

        # Greedily extend the path using Warnsdorff's rule.
        while len(cur_path) + len(added) < target_len:
            moves = board.get_valid_moves(r, c)
            if not moves:
                break

            # Warnsdorff's rule: pick the move with the fewest onward valid moves.
            min_deg = 9  # A knight has at most 8 moves, so 9 is > any valid degree
            best_indices: List[int] = []
            for idx, (nr, nc) in enumerate(moves):
                deg = len(board.get_valid_moves(nr, nc))
                if deg < min_deg:
                    min_deg = deg
                    best_indices = [idx]
                elif deg == min_deg:
                    best_indices.append(idx)

            # Break ties randomly so different individuals explore different tours.
            chosen_idx = rng.choice(best_indices)
            # Gene i encodes the move from path[i] to path[i + 1].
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

        # Roll back the Warnsdorff extension before trying the next deeper rewind.
        for sr, sc in added:
            board.undo_visit(sr, sc)
        for gene_idx, old_val in edited_genes:
            cand_chrom[gene_idx] = old_val

    # Restore the original undone squares onto board if we didn't finish early.
    for sr, sc in reversed(undone):
        board.visit_square(sr, sc, len(cur_path))
        cur_path.append((sr, sc))

    # If a rewind improved the path (but < target_len), resync board to best_path.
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
    path, board = decode(current, n, start)  # Decode once; subsequent tweaks mutate board in-place
    current_len = len(path)

    if current_len == n * n:
        return current, 1.0

    # Phase 1: First-improvement 1-opt hill climbing on genes near the dead end.
    for _ in range(max_steps):
        if current_len < 2:
            break

        improved = False
        # path[current_len - 1] is the dead-end square (0 valid moves), so the last
        # gene that actually chose a move is at index current_len - 2.
        end_idx = min(current_len - 2, len(current) - 1)
        start_idx = max(0, end_idx - window + 1)

        # Walk backward from end_idx to start_idx, undoing one square per step so
        # the prefix board state up to path[idx] is always ready without re-decoding.
        for idx in range(end_idx, start_idx - 1, -1):
            board.undo_visit(*path[idx + 1])
            r, c = path[idx]
            moves = board.get_valid_moves(r, c)
            num_moves = len(moves)
            if num_moves <= 1:
                continue  # Only 1 (or 0) move possible here; changing the gene can't help

            original_gene = current[idx]
            # decode() picks moves[gene % num_moves], so values with the same remainder
            # produce the exact same move; track seen remainders to skip duplicates.
            orig_rem = original_gene % num_moves
            seen_rems = {orig_rem}

            for val in range(num_moves):
                if val in seen_rems:
                    continue
                seen_rems.add(val)

                # Apply candidate move at idx and simulate the remaining suffix.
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
                    # Accept first improvement immediately; board already matches new path.
                    path = path[: idx + 1] + added
                    current_len = new_len
                    improved = True
                    if current_len == n * n:
                        return current, 1.0
                    break

                # Undo the failed suffix simulation before testing the next move.
                for sr, sc in added:
                    board.undo_visit(sr, sc)

            if improved:
                break
            current[idx] = original_gene

        if not improved:
            # Restore the squares undone while scanning [end_idx .. start_idx]
            # so board matches path for Phase 2 / ma_fitness.
            for k in range(start_idx + 1, end_idx + 2):
                board.visit_square(*path[k], k)
            break

    # Phase 2: Warnsdorff-guided suffix repair if hill climbing didn't finish the tour.
    if len(path) < n * n:
        current, path = _warnsdorff_suffix_repair(current, path, board, n, rng)

    return current, ma_fitness(path, board, n)


def solve_knights_tour_ma(
    board: Board,
    start_row: int,
    start_col: int,
    params: Optional[Dict[str, float]] = None,
    history: Optional[list] = None,
):
    """Solve the Knight's Tour using a Memetic Algorithm (GA + Hill Climbing + Warnsdorff)."""
    n = board.n
    start = (start_row, start_col)

    # Prompt the user for parameters (matching GA's interactive flow) unless
    # a parameter dictionary was explicitly passed in.
    if params is None:
        params = get_user_ma_parameters()

    population_size = int(params["population_size"])
    elite_size = int(params["elite_size"])
    mutation_rate = float(params["mutation_rate"])
    crossover_rate = float(params["crossover_rate"])
    max_generations = int(params["max_generations"])
    ls_steps = int(params["ls_steps"])
    ls_window = int(params["ls_window"])
    stagnation_limit = int(params["stagnation_limit"])

    rng = random  # Use global random module so external random.seed(...) controls MA

    # Initialize population and apply local search ("individual learning") to each.
    raw_pop = initial_population(n, population_size)
    evaluated = [
        local_search(ch, n, start, max_steps=ls_steps, window=ls_window, rng=rng)
        for ch in raw_pop
    ]
    # Unpack (chromosome, fitness) pairs into parallel lists.
    population = [ch for ch, _ in evaluated]
    fitnesses = [fit for _, fit in evaluated]

    best_chromosome = population[0].copy()
    best_fitness = 0.0
    generation = 1            # 1-indexed generation counter to match GA output
    stagnation_count = 0
    restart_count = 0

    while True:
        # Find the index of the highest-fitness individual in the current generation.
        gen_best_idx = max(range(len(population)), key=lambda i: fitnesses[i])
        if fitnesses[gen_best_idx] > best_fitness:
            best_fitness = fitnesses[gen_best_idx]
            best_chromosome = population[gen_best_idx].copy()
            stagnation_count = 0
        else:
            stagnation_count += 1

        # Print best, average, and worst fitness for every generation (same format as GA).
        print(f"Generation {generation}: {population_stats(fitnesses)}")

        if history is not None:
            history.append((
                best_fitness,
                sum(fitnesses) / len(fitnesses),
                min(fitnesses)
            ))

        # Stop if a full tour is found or we hit the generation limit.
        if should_terminate(best_fitness, generation, max_generations):
            break

        # Stagnation restart: keep top 1-2 elites and replace the rest with fresh
        # random chromosomes refined by local_search to escape local optima.
        if stagnation_count >= stagnation_limit:
            print("\n========== STAGNATION DETECTED ==========")
            print(f"No improvement for {stagnation_count} generations.")
            print("Restarting population...")

            elites = select_elites(population, fitnesses, min(elite_size, 2))
            # *decode(...) unpacks the (path, board) tuple as the first two args to ma_fitness.
            elite_fits = [
                ma_fitness(*decode(el, n, start), n) for el in elites
            ]
            new_population = elites
            new_fitnesses = elite_fits
            # Convert lists to tuples (hashable) so we can track duplicates in a set.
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
            restart_count += 1
            stagnation_count = 0
            print("Population restart:", restart_count)
            print("Best fitness preserved:", best_fitness)
            generation += 1
            continue

        # Elitism: carry the best individuals unchanged into the next generation.
        elites = select_elites(population, fitnesses, elite_size)
        elite_indices = sorted(
            range(len(population)), key=lambda i: fitnesses[i], reverse=True
        )[:elite_size]
        new_population = elites
        new_fitnesses = [fitnesses[i] for i in elite_indices]
        seen = {tuple(el) for el in new_population}

        # Global search (selection + crossover + mutation) + local search on offspring.
        while len(new_population) < population_size:
            parent1 = tournament_selection(population, fitnesses)
            parent2 = tournament_selection(population, fitnesses)

            child1, child2 = single_point_crossover(
                parent1, parent2, crossover_rate=crossover_rate
            )

            for child in (child1, child2):
                if len(new_population) >= population_size:
                    break
                child = mutate(child, mutation_rate)
                child, child_fit = local_search(
                    child, n, start, max_steps=ls_steps, window=ls_window, rng=rng
                )
                # Diversity guard: if child already exists in new_population, apply a
                # stronger mutation and re-run local search to avoid duplicates.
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

    print("\n========== EVOLUTION FINISHED ==========")
    print("Generations:", generation)
    print("Best fitness:", best_fitness)
    print("Population restarts:", restart_count)

    # If a full tour was found, write its move numbers (0 .. n*n-1) onto board.
    # if best_fitness >= 1.0:
    #     path, _ = decode(best_chromosome, n, start)
    #     for step, (r, c) in enumerate(path):
    #         board.visit_square(r, c, step)
    #     return True

    path, _ = decode(best_chromosome, n, start)
    for step, (r, c) in enumerate(path):
        board.visit_square(r, c, step)

    return best_fitness >= 1.0, generation

    return False
