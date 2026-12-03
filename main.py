
import random
import time
from board.board import Board
from algorithms.heuristic_backtracking import solve_knights_tour

# testing

n = int(input("Enter the board size: "))

if n in [2, 3, 4]:
    print("No Knight's Tour exists for this board size.")
else:
    board = Board(n)

    start_row = random.randint(0, n - 1)
    start_col = random.randint(0, n - 1)

    print(f"Random starting position: ({start_row}, {start_col})")


    print("1.Backtracking 2.GA 3.MA")
    algorithm = int(input("Choose Algorithm number: "))

    if algorithm == 1:
        start_time = time.perf_counter()
        result = solve_knights_tour(board, start_row, start_col)
        end_time = time.perf_counter()

    # elif algorithm == 2:
    #
    #
    # elif algorithm == 3:
    #
    #
    # else:
    #     print("Invalid choice.")
    #     exit()


    if result:
        print("Solution found!")
        board.display()
    else:
        print("No solution found.")

    execution_time = end_time - start_time

    print(f"Execution time: {execution_time:.6f} seconds")