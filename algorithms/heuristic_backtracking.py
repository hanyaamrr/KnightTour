
def heuristic_solve_knights_tour(board, start_row, start_col):
    n = board.n

    board.visit_square(start_row, start_col, 0)

    # to get the square closest to the edge and with the least amount of onward moves
    def get_priority(row, col):

        onward_moves = len(board.get_valid_moves(row, col))

        return onward_moves

    def solve(row, col, move_number):

        if move_number == n * n - 1:
            return True
        # all squares visited (won)

        valid_moves = board.get_valid_moves(row, col)

        priorities = []

        for move in valid_moves:
            next_row, next_col = move

            priority = get_priority(next_row, next_col)

            priorities.append((priority, move))

        priorities.sort()

        for priority, move in priorities:
            next_row, next_col = move

            board.visit_square(
                next_row, next_col, move_number + 1
            )

            if solve(next_row, next_col, move_number + 1):
                return True

            # undo only if this path fails
            board.undo_visit(next_row, next_col)

        return False

    return solve(start_row, start_col, 0)