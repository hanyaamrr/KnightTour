
import tkinter as tk


class BoardVisualization:
    def __init__(self, ui):
        self.ui = ui

    def board_geometry(self):
        width = self.ui.canvas.winfo_width()
        height = self.ui.canvas.winfo_height()
        size = max(1, min(width, height) - 20)
        cell = size / self.ui.board.n
        return (width - size) / 2, (height - size) / 2, cell

    def draw_board(self):
        ui = self.ui
        if not hasattr(ui, "canvas"):
            return

        ui.canvas.delete("all")
        n = ui.board.n
        x0, y0, cell = self.board_geometry()

        for row in range(n):
            for col in range(n):
                x1, y1 = x0 + col * cell, y0 + row * cell
                x2, y2 = x1 + cell, y1 + cell
                color = ui.board_light if (row + col) % 2 == 0 else ui.board_dark

                ui.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=color, outline=""
                )

                move = ui.board.board[row][col]
                if move >= 0:
                    ui.canvas.create_text(
                        (x1 + x2) / 2, (y1 + y2) / 2,
                        text=str(move),
                        fill="white" if (row + col) % 2 else ui.text,
                        font=("Segoe UI", max(9, int(cell * 0.18)), "bold")
                    )

        if ui.solution_path:
            points = []
            for row, col in ui.solution_path:
                points.extend((
                    x0 + (col + 0.5) * cell,
                    y0 + (row + 0.5) * cell
                ))
            if len(points) > 2:
                ui.canvas.create_line(
                    *points, fill="#0ea5e9",
                    width=max(2, cell * 0.035), arrow=tk.LAST
                )

        ui.canvas.create_text(
            x0 + (ui.start_col + 0.5) * cell,
            y0 + (ui.start_row + 0.5) * cell,
            text="♞", fill="#dc2626",
            font=("Segoe UI Symbol", max(22, int(cell * 0.6)), "bold")
        )

        for step, (row, col) in enumerate(ui.solution_path):
            ui.canvas.create_text(
                x0 + (col + 0.5) * cell,
                y0 + (row + 0.5) * cell,
                text=str(step), fill="#0f172a",
                font=("Segoe UI", max(8, int(cell * 0.15)), "bold")
            )