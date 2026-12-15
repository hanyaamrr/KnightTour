import random
import time

from algorithms.basic_backtracking import solve_knights_tour
from algorithms.heuristic_backtracking import heuristic_solve_knights_tour
from algorithms.memetic_algorithm import solve_knights_tour_ma
from board.board import Board
from algorithms.genetic_algorithm import genetic_solve_knights_tour

def get_integer(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Please enter a valid number.")
def choose_board_size():
    while True:
        n = get_integer("Enter the board size: ")

        if n <= 0:
            print("Board size must be a positive number.")
        elif n in [2, 3, 4]:
            print("No Knight's Tour exists for this board size.")
        else:
            return n

def choose_algorithm():
    print("\nChoose an algorithm:")
    print("1. Backtracking")
    print("2. Heuristic Backtracking")
    print("3. Genetic Algorithm (GA)")
    print("4. Memetic Algorithm (MA)")

    while True:
        choice = get_integer("Enter algorithm number: ")

        if choice in [1, 2, 3, 4]:
            return choice

        print("Invalid choice. Choose 1, 2, 3, or 4")

def choose_starting_position(n):
    print("\nChoose starting position:")
    print("1. Random position")
    print("2. Enter position manually")

    while True:
        choice = get_integer("Enter your choice: ")

        if choice == 1:
            start_row = random.randint(0, n - 1)
            start_col = random.randint(0, n - 1)
            break

        elif choice == 2:
            start_row = get_integer(f"Enter row (0-{n - 1}): ")
            start_col = get_integer(f"Enter column (0-{n - 1}): ")

            if not (0 <= start_row < n and 0 <= start_col < n):
                print("Invalid starting position! Choose coordinates within the board.")
                continue

            break

        else:
            print("Invalid choice. Choose 1 or 2.")

    print(f"Starting position: ({start_row}, {start_col})")

    return start_row, start_col

def main():
    n = choose_board_size()

    board = Board(n)
    start_row, start_col = choose_starting_position(n)
    if not board.has_possible_start(start_row, start_col):
        print("No Knight's Tour is possible from this starting position.")
        return

    algorithm = choose_algorithm()

    if algorithm == 1:
        print("\nRunning Backtracking...")
        start_time = time.perf_counter()
        result = solve_knights_tour(board, start_row, start_col)
        end_time = time.perf_counter()

    elif algorithm == 2:
        print("\nRunning Backtracking with Heuristics...")
        start_time= time.perf_counter()
        result= heuristic_solve_knights_tour(board, start_row, start_col)
        end_time= time.perf_counter()

    elif algorithm == 3:
        print("\nRunning Genetic Algorithm...")
        start_time = time.perf_counter()

        result, generations = genetic_solve_knights_tour(
            board,
            start_row, start_col, 200, 5, 0.05, 0.8, 1000, 50
        )
        end_time = time.perf_counter()
        print(f"Generations: {generations}")

    elif algorithm == 4:
        print("\nRunning Memetic Algorithm...")
        start_time = time.perf_counter()
        result, generations = solve_knights_tour_ma(board, start_row, start_col)
        end_time = time.perf_counter()
        print(f"Generations: {generations}")

    execution_time = end_time - start_time

    if result:
        print("\nSolution found!")
        board.display()
    else:
        print("\nNo solution found.")

    print(f"\nExecution time: {execution_time:.6f} seconds")


if __name__ == "__main__":
    main()
