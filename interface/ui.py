
import random
import threading
import tkinter as tk
from tkinter import ttk, messagebox
import time

from board.board import Board
from algorithms.basic_backtracking import solve_knights_tour
from algorithms.heuristic_backtracking import heuristic_solve_knights_tour
from interface.visualization import BoardVisualization


class KnightsTourUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Knight's Tour Solver")
        self.root.geometry("900x600")
        self.root.minsize(900, 600)
        self.root.configure(bg="white")

        self.bg = "White"
        self.text = "Black"
        self.muted = "#64748b"
        self.error = "#b91c1c"
        self.board_light = "#f1f5f9"
        self.board_dark = "#334155"
        self.font = ("Segoe UI", 10)

        self.board_size = tk.StringVar(value="5")
        self.algorithm = tk.StringVar(value="Heuristic Backtracking")
        self.start_row = 0
        self.start_col = 0
        self.board = Board(5)
        self.solution_path = []
        self.solving = False
        self.locked = False

        self.evolution_vars = {
            "Population size": tk.StringVar(),
            "Elite size": tk.StringVar(),
            "Mutation rate": tk.StringVar(),
            "Crossover rate": tk.StringVar(),
            "Max generations": tk.StringVar(),
            "Stagnation limit": tk.StringVar(),
            "Local search steps": tk.StringVar(),
            "Local search window": tk.StringVar()
        }

        self.build_interface()
        self.visualization = BoardVisualization(self)
        self.visualization.draw_board()
        self.board_size.trace_add("write", self.board_size_changed)

    def build_interface(self):
        content = tk.Frame(self.root, bg=self.bg)
        content.pack(fill="both", expand=True, padx=18, pady=18)

        left = tk.Frame(content, bg=self.bg, width=340)
        left.pack(side="left", fill="y", padx=(0, 16))
        left.pack_propagate(False)

        scroll = tk.Canvas(left, bg=self.bg, highlightthickness=0)
        bar = ttk.Scrollbar(left, orient="vertical", command=scroll.yview)
        scroll.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        scroll.pack(side="left", fill="both", expand=True)

        self.controls = tk.Frame(scroll, bg=self.bg, padx=20, pady=18)
        window = scroll.create_window(
            (0, 0), window=self.controls, anchor="nw"
        )

        self.controls.bind(
            "<Configure>",
            lambda event: scroll.configure(scrollregion=scroll.bbox("all"))
        )
        scroll.bind(
            "<Configure>",
            lambda event: scroll.itemconfigure(window, width=event.width)
        )

        right = tk.Frame(content, bg=self.bg)
        right.pack(side="right", fill="both", expand=True)

        self.build_controls()
        self.build_board(right)

    def build_controls(self):
        tk.Label(
            self.controls, text="BOARD SETTINGS",
            bg=self.bg, fg=self.text,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", pady=(12, 8))

        row = tk.Frame(self.controls, bg=self.bg)
        row.pack(fill="x")

        tk.Label(
            row, text="Board size",
            bg=self.bg, fg=self.text, font=self.font
        ).pack(side="left")

        tk.Entry(
            row, textvariable=self.board_size, width=9,
            font=self.font, bg=self.bg, fg=self.text,
            relief="solid", bd=1
        ).pack(side="right", ipady=6)

        self.size_error = tk.Label(
            self.controls, text="", bg=self.bg,
            fg=self.error, font=("Segoe UI", 9)
        )
        self.size_error.pack(anchor="w", pady=(4, 0))

        start = tk.Frame(self.controls, bg=self.bg)
        start.pack(fill="x", pady=12)

        self.start_label = tk.Label(
            start, text="Start: (0, 0)",
            bg=self.bg, fg=self.text, font=self.font
        )
        self.start_label.pack(side="left")

        tk.Button(
            start, text="Random start", command=self.random_start,
            font=("Segoe UI", 10, "bold"),
            bg=self.board_dark, fg="white",
            activebackground=self.board_dark, activeforeground="white",
            relief="flat", bd=0, padx=15, pady=9, cursor="hand2"
        ).pack(side="right")

        tk.Label(
            self.controls, text="ALGORITHM",
            bg=self.bg, fg=self.text,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", pady=(12, 8))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Solver.TCombobox", font=self.font, padding=7,
            fieldbackground=self.bg, background=self.bg,
            foreground=self.text
        )

        self.algorithm_box = ttk.Combobox(
            self.controls, textvariable=self.algorithm,
            values=("Backtracking Algorithm", "Heuristic Backtracking",
                    "Genetic Algorithm", "Memetic Algorithm"),
            state="readonly", style="Solver.TCombobox"
        )
        self.algorithm_box.pack(fill="x")

        self.validation_label = tk.Label(
            self.controls, text="", bg=self.bg,
            fg=self.error, font=("Segoe UI", 9)
        )
        self.validation_label.pack(anchor="w", pady=6)

        self.evolution_section = tk.Frame(
            self.controls, bg=self.bg
        )

        tk.Label(
            self.evolution_section, text="EVOLUTION SETTINGS",
            bg=self.bg, fg=self.text,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=(10, 6))

        self.parameter_rows = {}

        for name, variable in self.evolution_vars.items():
            row = tk.Frame(self.evolution_section, bg=self.bg)
            row.pack(fill="x", pady=4)

            tk.Label(
                row, text=name, bg=self.bg,
                fg=self.text, font=("Segoe UI", 9)
            ).pack(side="left")

            tk.Entry(
                row, textvariable=variable, width=9,
                font=self.font, bg=self.bg, fg=self.text,
                relief="solid", bd=1
            ).pack(side="right", ipady=4)

            self.parameter_rows[name] = row

        self.status = tk.Label(
            self.controls,
            text="Choose an algorithm and press Solve",
            bg=self.bg, fg=self.muted,
            font=("Segoe UI", 9)
        )
        self.status.pack(fill="x", pady=14)

        buttons = tk.Frame(self.controls, bg=self.bg)
        buttons.pack(fill="x", pady=(0, 10))

        tk.Button(
            buttons, text="Reset", command=self.reset_board,
            font=("Segoe UI", 10, "bold"),
            bg=self.board_dark, fg="white",
            activebackground=self.board_dark, activeforeground="white",
            relief="flat", bd=0, padx=15, pady=9, cursor="hand2"
        ).pack(side="left", fill="x", expand=True, padx=(0, 5))

        tk.Button(
            buttons, text="Solve", command=self.solve,
            font=("Segoe UI", 10, "bold"),
            bg=self.board_dark, fg="white",
            activebackground=self.board_dark, activeforeground="white",
            relief="flat", bd=0, padx=15, pady=9, cursor="hand2"
        ).pack(side="left", fill="x", expand=True, padx=(5, 0))

    def build_board(self, parent):
        top = tk.Frame(parent, bg=self.bg)
        top.pack(fill="x", padx=20, pady=18)

        tk.Label(
            top, text="BOARD", bg=self.bg,
            fg=self.text, font=("Segoe UI", 13, "bold")
        ).pack(side="left")

        tk.Label(
            top, text="Click a square to choose the start",
            bg=self.bg, fg=self.muted,
            font=("Segoe UI", 9)
        ).pack(side="right")

        self.canvas = tk.Canvas(
            parent, bg=self.bg, highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True, padx=20, pady=8)
        self.canvas.bind("<Button-1>", self.choose_start)
        self.canvas.bind(
            "<Configure>",
            lambda event: self.visualization.draw_board()
        )

        self.result = tk.Label(
            parent, text="", bg=self.bg,
            fg=self.text, font=("Segoe UI", 11, "bold")
        )
        self.result.pack(pady=14)

    def valid_size(self, show_error=True):
        try:
            n = int(self.board_size.get())
            if n <= 0:
                raise ValueError
        except ValueError:
            n = None

        if n is None:
            message = "Enter a positive whole number"
        elif n in (1, 2, 3, 4):
            message = "A knight's tour is not possible on sizes 1, 2, 3, or 4"
        else:
            self.size_error.config(text="")
            return n

        if show_error:
            self.size_error.config(text=message)

        return None

    def board_size_changed(self, *args):
        if self.solving:
            return

        n = self.valid_size(False)
        if n is None or n == self.board.n:
            return

        self.board = Board(n)
        self.start_row = self.start_col = 0
        self.clear_solution()
        self.update_start_label()
        self.validation_label.config(text="")
        self.visualization.draw_board()

    def clear_solution(self):
        self.solution_path = []
        self.result.config(text="")

    def update_start_label(self):
        self.start_label.config(
            text=f"Start: ({self.start_row}, {self.start_col})"
        )

    def reset_board(self):

        self.locked = False

        if self.solving:
            return

        n = self.valid_size()
        if n is None:
            return

        self.board = Board(n)
        self.start_row = self.start_col = 0
        self.clear_solution()
        self.update_start_label()
        self.status.config(text="Board reset!")
        self.validation_label.config(text="")
        self.visualization.draw_board()

    def random_start(self):
        if self.solving or self.locked:
            return

        n = self.valid_size()
        if n is None:
            return

        possible = [
            (row, col)
            for row in range(n)
            for col in range(n)
            if self.board.has_possible_start(row, col)
        ]

        self.start_row, self.start_col = random.choice(possible)
        self.board = Board(n)
        self.clear_solution()
        self.update_start_label()
        self.validation_label.config(text="")
        self.visualization.draw_board()

    def choose_start(self, event):
        if self.solving or self.locked:
            return

        x0, y0, cell = self.visualization.board_geometry()
        col = int((event.x - x0) // cell)
        row = int((event.y - y0) // cell)

        if 0 <= row < self.board.n and 0 <= col < self.board.n:
            if not self.board.has_possible_start(row, col):
                messagebox.showerror(
                    "Invalid starting square",
                    f"No possible Knight's Tour can start from ({row}, {col})"
                )
                return

            self.start_row, self.start_col = row, col
            self.clear_solution()
            self.update_start_label()
            self.validation_label.config(text="")
            self.visualization.draw_board()

    def solve(self):
        if self.solving:
            return

        n = self.valid_size()
        if n is None:
            return

        algorithm = self.algorithm.get()

        if not self.board.has_possible_start(self.start_row, self.start_col):
            messagebox.showerror(
                "Invalid starting square",
                f"No possible Knight's Tour can start from "
                f"({self.start_row}, {self.start_col})."
            )
            return

        self.validation_label.config(text="")
        self.board = Board(n)
        self.clear_solution()
        self.solving = True
        self.status.config(text="Solving...")
        self.visualization.draw_board()

        threading.Thread(
            target=self.run_solver,
            args=(algorithm, n),
            daemon=True
        ).start()

    def run_solver(self, algorithm, n):
        start_time = time.perf_counter()

        if algorithm == "Backtracking Algorithm":
            success = solve_knights_tour(
                self.board, self.start_row, self.start_col
            )
        else:
            success = heuristic_solve_knights_tour(
                self.board, self.start_row, self.start_col
            )

        execution_time = time.perf_counter() - start_time

        path = sorted(
            (self.board.board[row][col], row, col)
            for row in range(n)
            for col in range(n)
            if self.board.board[row][col] >= 0
        )
        path = [(row, col) for move, row, col in path] if success else []

        self.root.after(0, setattr, self, "solving", False)
        self.root.after(0, setattr, self, "solution_path", path)
        self.root.after(0, setattr, self, "locked", True)
        self.root.after(
            0,
            lambda: self.status.config(
                text=f"Finished in {execution_time:.4f} seconds."
            )
        )
        self.root.after(
            0,
            lambda: self.result.config(
                text=f"Solution found: {len(path)} squares visited"
                if success else "No solution found"
            )
        )
        self.root.after(0, self.visualization.draw_board)


if __name__ == "__main__":
    root = tk.Tk()
    app = KnightsTourUI(root)
    root.mainloop()
