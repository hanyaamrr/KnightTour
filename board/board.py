
class Board:
    def __init__(self, n):
        self.n = n

        # create board
        self.board = [[-1 for _ in range(n)] for _ in range(n)]
        # -1: unvisited, 0: starting, n: nth move

        # the 8 possible moves of the knight
        self.row_moves = [2, 1, -1, -2, -2, -1, 1, 2]
        self.col_moves = [1, 2, 2, 1, -1, -2, -2, -1]
        # +ve row: move down, +ve col: move right

    def display(self):
        for row in self.board:
            print(" ".join(f"{cell:3}" for cell in row))

    def get_valid_moves(self, row, col):
        valid_moves = []

        for i in range(8):
            new_row = row + self.row_moves[i]
            new_col = col + self.col_moves[i]

            if (0 <= new_row < self.n and
                    0 <= new_col < self.n and
                    self.board[new_row][new_col] == -1):
                valid_moves.append((new_row, new_col))

        return valid_moves

    def visit_square(self, row, col, move_number):
        self.board[row][col] = move_number

    # for backtracking
    def undo_visit(self, row, col):
        self.board[row][col] = -1

    def reset_board(self):
        self.board = [[-1 for _ in range(self.n)] for _ in range(self.n)]

    def has_possible_start(self, row, col):
        if not (0 <= row < self.n and 0 <= col < self.n):
            return False

        if self.n % 2 == 1:
            return (row + col) % 2 == 0

        return True