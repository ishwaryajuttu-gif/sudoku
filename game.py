# Game Name: Sudoku Puzzle
# Team Members:  Jasmitha N R V, Ishwarya J S, Saijayni M S
# Time spent: 1 week

import copy
import time
import random
import tkinter as tk
from tkinter import messagebox

# CORE LOGIC
def create_empty_board():
    return [[0] * 9 for _ in range(9)]

def is_valid(board, row, col, num):
    if num in board[row]:
        return False
    if num in [board[r][col] for r in range(9)]:
        return False
    box_row, box_col = (row // 3) * 3, (col // 3) * 3
    for r in range(box_row, box_row + 3):
        for c in range(box_col, box_col + 3):
            if board[r][c] == num:
                return False
    return True

def solve(board):
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                for num in range(1, 10):
                    if is_valid(board, row, col, num):
                        board[row][col] = num
                        if solve(board):
                            return True
                        board[row][col] = 0
                return False
    return True

def generate_solved_board():
    board = create_empty_board()
    numbers = list(range(1, 10))
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                random.shuffle(numbers)
                for num in numbers:
                    if is_valid(board, row, col, num):
                        board[row][col] = num
                        if solve(board):
                            return board
                        board[row][col] = 0
                return None
    return board

def count_solutions(board, limit=2):
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                count = 0
                for num in range(1, 10):
                    if is_valid(board, row, col, num):
                        board[row][col] = num
                        count += count_solutions(board, limit)
                        board[row][col] = 0
                        if count >= limit:
                            return count
                return count
    return 1

def generate_puzzle(difficulty="Medium"):
    remove_counts = {"Easy": 30, "Medium": 45, "Hard": 55}
    to_remove = remove_counts.get(difficulty, 45)

    solved_board = generate_solved_board()
    puzzle = copy.deepcopy(solved_board)
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)

    removed = 0
    for r, c in cells:
        if removed >= to_remove:
            break
        backup = puzzle[r][c]
        puzzle[r][c] = 0
        if count_solutions(copy.deepcopy(puzzle)) == 1:
            removed += 1
        else:
            puzzle[r][c] = backup

    return puzzle, solved_board
# COLORS
BG_COLOR       = "#1e1e2e"
GRID_BG        = "#2a2a3e"
CELL_BG        = "#2a2a3e"
CELL_SELECTED  = "#3d5a80"
CELL_HIGHLIGHT = "#2e4060"
CELL_LOCKED    = "#1e1e2e"

TEXT_GIVEN  = "#e0e0e0"
TEXT_USER   = "#79b8ff"
TEXT_ERROR  = "#ff6b6b"
TEXT_SOLVED = "#57cc99"

BTN_BG     = "#3d5a80"
BTN_HOVER  = "#4a6fa5"
BTN_TEXT   = "#ffffff"
BTN_GREEN  = "#57cc99"
BTN_RED    = "#e05c5c"

BORDER_THICK = "#aaaacc"
BORDER_THIN  = "#444466"

# APP
class SudokuApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        # Game state
        self.puzzle     = None
        self.solution   = None
        self.locked     = None
        self.user_board = None
        self.selected   = None
        self.difficulty = tk.StringVar(value="Medium")
        self.errors     = 0
        self.max_errors = 3

        # Timer
        self.start_time = None
        self.elapsed    = 0
        self.timer_id   = None

        self._build_menu()
    # MENU SCREEN
    def _build_menu(self):
        self._stop_timer()
        self._clear_window()

        frame = tk.Frame(self.root, bg=BG_COLOR, padx=40, pady=30)
        frame.pack()

        tk.Label(frame, text="SUDOKU", font=("Helvetica", 36, "bold"),
                 bg=BG_COLOR, fg=TEXT_SOLVED).pack(pady=(10, 4))
        tk.Label(frame, text="Train your brain", font=("Helvetica", 11),
                 bg=BG_COLOR, fg="#888899").pack(pady=(0, 20))

        tk.Label(frame, text="Select Difficulty",
                 font=("Helvetica", 12, "bold"),
                 bg=BG_COLOR, fg=TEXT_GIVEN).pack(pady=(0, 8))

        rb_frame = tk.Frame(frame, bg=BG_COLOR)
        rb_frame.pack()
        for level in ["Easy", "Medium", "Hard"]:
            tk.Radiobutton(
                rb_frame, text=level,
                variable=self.difficulty, value=level,
                font=("Helvetica", 11),
                bg=BG_COLOR, fg=TEXT_GIVEN,
                selectcolor=BTN_BG,
                activebackground=BG_COLOR,
                activeforeground=TEXT_GIVEN,
                indicatoron=0,
                width=8, pady=6,
                relief="flat", bd=0,
                cursor="hand2"
            ).pack(side="left", padx=4)

        self._make_button(frame, "▶  START GAME",
                          self._start_game,
                          bg=BTN_GREEN, width=20).pack(pady=20)
    # START GAME

    def _start_game(self):
        self._clear_window()
        diff = self.difficulty.get()

        loading = tk.Label(self.root,
                           text=f"Generating {diff} puzzle...",
                           font=("Helvetica", 14),
                           bg=BG_COLOR, fg=TEXT_USER)
        loading.pack(pady=40)
        self.root.update()

        self.puzzle, self.solution = generate_puzzle(diff)
        self.user_board = copy.deepcopy(self.puzzle)
        self.locked = [[self.puzzle[r][c] != 0 for c in range(9)] for r in range(9)]
        self.selected = None
        self.errors   = 0
        self.elapsed  = 0

        loading.destroy()
        self._build_game_screen()
        self._start_timer()

    # GAME SCREEN
    def _build_game_screen(self):
        self._clear_window()

        main = tk.Frame(self.root, bg=BG_COLOR, padx=20, pady=15)
        main.pack()

        # Top bar
        top = tk.Frame(main, bg=BG_COLOR)
        top.pack(fill="x", pady=(0, 6))

        tk.Label(top, text="SUDOKU", font=("Helvetica", 20, "bold"),
                 bg=BG_COLOR, fg=TEXT_SOLVED).pack(side="left")
        tk.Label(top, text=f"  {self.difficulty.get()}",
                 font=("Helvetica", 11), bg=BG_COLOR,
                 fg="#888899").pack(side="left")

        self.error_label = tk.Label(top,
                                    text=f"Mistakes: {self.errors}/{self.max_errors}",
                                    font=("Helvetica", 11),
                                    bg=BG_COLOR, fg=TEXT_ERROR)
        self.error_label.pack(side="right")

        # Timer
        self.timer_label = tk.Label(main, text="⏱  00:00",
                                    font=("Helvetica", 13, "bold"),
                                    bg=BG_COLOR, fg=TEXT_USER)
        self.timer_label.pack(anchor="w", pady=(0, 6))

        # Canvas
        canvas_size = 450
        self.canvas = tk.Canvas(main, width=canvas_size, height=canvas_size,
                                bg=GRID_BG, highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_click)
        self.root.bind("<Key>", self._on_key)

        self.cell_size = canvas_size // 9
        self._refresh()

        # Number pad
        pad = tk.Frame(main, bg=BG_COLOR)
        pad.pack(pady=8)
        for n in range(1, 10):
            tk.Button(pad, text=str(n),
                      font=("Helvetica", 14, "bold"),
                      bg=CELL_HIGHLIGHT, fg=TEXT_USER,
                      width=3, height=1,
                      relief="flat", bd=0, cursor="hand2",
                      command=lambda x=n: self._input_number(x)
                      ).pack(side="left", padx=3)

        # Buttons
        btn_row = tk.Frame(main, bg=BG_COLOR)
        btn_row.pack(pady=6)
        self._make_button(btn_row, "💡 Hint",  self._give_hint,  width=10).pack(side="left", padx=4)
        self._make_button(btn_row, "🗑 Clear", self._clear_cell, width=10).pack(side="left", padx=4)
        self._make_button(btn_row, "✅ Solve", self._auto_solve, width=10).pack(side="left", padx=4)

        self._make_button(main, "🏠 Menu", self._build_menu,
                          bg=BTN_RED, width=20).pack(pady=4)

    # DRAWING
    def _draw_grid(self):
        self.canvas.delete("all")
        cs = self.cell_size

        for r in range(9):
            for c in range(9):
                x1, y1 = c * cs, r * cs
                x2, y2 = x1 + cs, y1 + cs

                if self.selected == (r, c):
                    color = CELL_SELECTED
                elif self.selected and (self.selected[0] == r or self.selected[1] == c):
                    color = CELL_HIGHLIGHT
                elif self.locked[r][c]:
                    color = CELL_LOCKED
                else:
                    color = CELL_BG

                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")

        # Thin lines
        for i in range(10):
            x = i * cs
            self.canvas.create_line(x, 0, x, 9 * cs, fill=BORDER_THIN, width=1)
            self.canvas.create_line(0, x, 9 * cs, x, fill=BORDER_THIN, width=1)

        # Thick box lines
        for i in range(0, 10, 3):
            x = i * cs
            self.canvas.create_line(x, 0, x, 9 * cs, fill=BORDER_THICK, width=2)
            self.canvas.create_line(0, x, 9 * cs, x, fill=BORDER_THICK, width=2)

    def _draw_numbers(self):
        cs = self.cell_size
        for r in range(9):
            for c in range(9):
                val = self.user_board[r][c]
                if val == 0:
                    continue
                x = c * cs + cs // 2
                y = r * cs + cs // 2
                if self.locked[r][c]:
                    color, font = TEXT_GIVEN, ("Helvetica", 16, "bold")
                elif val != self.solution[r][c]:
                    color, font = TEXT_ERROR, ("Helvetica", 16)
                else:
                    color, font = TEXT_USER, ("Helvetica", 16)
                self.canvas.create_text(x, y, text=str(val), fill=color, font=font)

    def _refresh(self):
        self._draw_grid()
        self._draw_numbers()
    # TIMER
    def _start_timer(self):
        self.start_time = time.time()
        self._tick()

    def _tick(self):
        self.elapsed = int(time.time() - self.start_time)
        if hasattr(self, "timer_label"):
            m, s = divmod(self.elapsed, 60)
            self.timer_label.config(text=f"⏱  {m:02d}:{s:02d}")
        self.timer_id = self.root.after(1000, self._tick)

    def _stop_timer(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
    # INPUT
    def _on_click(self, event):
        cs  = self.cell_size
        col = event.x // cs
        row = event.y // cs
        if 0 <= row < 9 and 0 <= col < 9:
            self.selected = (row, col)
            self._refresh()

    def _on_key(self, event):
        if not self.selected:
            return
        if event.char.isdigit() and event.char != "0":
            self._input_number(int(event.char))
        elif event.keysym in ("BackSpace", "Delete", "0"):
            self._clear_cell()
        elif event.keysym == "Up"    and self.selected[0] > 0:
            self.selected = (self.selected[0] - 1, self.selected[1])
        elif event.keysym == "Down"  and self.selected[0] < 8:
            self.selected = (self.selected[0] + 1, self.selected[1])
        elif event.keysym == "Left"  and self.selected[1] > 0:
            self.selected = (self.selected[0], self.selected[1] - 1)
        elif event.keysym == "Right" and self.selected[1] < 8:
            self.selected = (self.selected[0], self.selected[1] + 1)
        self._refresh()

    def _input_number(self, num):
        if not self.selected:
            return
        r, c = self.selected
        if self.locked[r][c]:
            return

        self.user_board[r][c] = num

        if num != self.solution[r][c]:
            self.errors += 1
            self.error_label.config(text=f"Mistakes: {self.errors}/{self.max_errors}")
            if self.errors >= self.max_errors:
                self._refresh()
                messagebox.showinfo("Game Over", "Too many mistakes!\nShowing the solution.")
                self._auto_solve()
                return

        self._refresh()
        self._check_win()

    def _clear_cell(self):
        if not self.selected:
            return
        r, c = self.selected
        if not self.locked[r][c]:
            self.user_board[r][c] = 0
            self._refresh()
    # GAME ACTIONS
    def _give_hint(self):
        empties = [(r, c) for r in range(9) for c in range(9)
                   if self.user_board[r][c] == 0]
        if not empties:
            return
        r, c = random.choice(empties)
        self.user_board[r][c] = self.solution[r][c]
        self.selected = (r, c)
        self._refresh()
        self._check_win()

    def _auto_solve(self):
        self._stop_timer()
        for r in range(9):
            for c in range(9):
                self.user_board[r][c] = self.solution[r][c]
        self._refresh()

    def _check_win(self):
        for r in range(9):
            for c in range(9):
                if self.user_board[r][c] != self.solution[r][c]:
                    return
        self._stop_timer()
        m, s = divmod(self.elapsed, 60)
        messagebox.showinfo("🎉 Congratulations!",
                            f"You solved the {self.difficulty.get()} puzzle!\n\n"
                            f"⏱ Time: {m:02d}:{s:02d}\n"
                            f"❌ Mistakes: {self.errors}")
    # HELPERS
    def _clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def _make_button(self, parent, text, command, bg=None, width=12):
        return tk.Button(
            parent, text=text, command=command,
            font=("Helvetica", 11, "bold"),
            bg=bg or BTN_BG, fg=BTN_TEXT,
            width=width, pady=6,
            relief="flat", bd=0,
            cursor="hand2",
            activebackground=BTN_HOVER,
            activeforeground=BTN_TEXT
        )

# MAIN
if __name__ == "__main__":
    root = tk.Tk()
    app  = SudokuApp(root)
    root.mainloop()
