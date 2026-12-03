

def solve_knights_tour(board, start_row, start_col):
    n = board.n

    board.visit_square(start_row, start_col, 0)

    def solve(row, col, move_number):

        # all squares have been visited
        if move_number == n * n - 1:
            return True

        valid_moves = board.get_valid_moves(row, col)

        for next_row, next_col in valid_moves:

            board.visit_square(
                next_row, next_col, move_number + 1
            )

            if solve(next_row, next_col, move_number + 1):
                return True

            board.undo_visit(next_row, next_col)

        return False

    return solve(start_row, start_col, 0)
