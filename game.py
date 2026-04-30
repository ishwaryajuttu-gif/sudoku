print("Welcome to the Sudoku game!")
# sudoku.py - Phase 1: Core Logic

import random

# ─────────────────────────────────────────
# 1. BOARD REPRESENTATION
# ─────────────────────────────────────────

def create_empty_board():
    """Creates a 9x9 grid filled with zeros (0 = empty cell)."""
    return [[0] * 9 for _ in range(9)]

def print_board(board):
    """Prints the board in a readable Sudoku format."""
    for i, row in enumerate(board):
        if i % 3 == 0 and i != 0:
            print("- " * 11)
        for j, val in enumerate(row):
            if j % 3 == 0 and j != 0:
                print("| ", end="")
            print(f"{val if val != 0 else '.'} ", end="")
        print()


# ─────────────────────────────────────────
# 2. VALIDATOR
# ─────────────────────────────────────────

def is_valid(board, row, col, num):
    """Check if placing num at (row, col) is valid."""

    # Check row
    if num in board[row]:
        return False

    # Check column
    if num in [board[r][col] for r in range(9)]:
        return False

    # Check 3x3 box
    box_row, box_col = (row // 3) * 3, (col // 3) * 3
    for r in range(box_row, box_row + 3):
        for c in range(box_col, box_col + 3):
            if board[r][c] == num:
                return False

    return True


# ─────────────────────────────────────────
# 3. SOLVER (Backtracking)
# ─────────────────────────────────────────

def solve(board):
    """Solves the board in-place using backtracking. Returns True if solved."""
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:  # Find empty cell
                for num in range(1, 10):
                    if is_valid(board, row, col, num):
                        board[row][col] = num
                        if solve(board):
                            return True
                        board[row][col] = 0  # Backtrack
                return False  # No valid number found
    return True  # All cells filled


# ─────────────────────────────────────────
# 4. PUZZLE GENERATOR
# ─────────────────────────────────────────

def generate_solved_board():
    """Generates a fully solved Sudoku board."""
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
                return None  # Trigger backtrack
    return board

def generate_puzzle(difficulty="medium"):
    """Generates a puzzle by removing cells from a solved board."""
    board = generate_solved_board()

    # Number of cells to remove based on difficulty
    removals = {
        "easy":   30,
        "medium": 45,
        "hard":   55
    }

    cells_to_remove = removals.get(difficulty, 45)
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)

    for r, c in cells[:cells_to_remove]:
        board[r][c] = 0

    return board


# ─────────────────────────────────────────
# TEST
# ─────────────────────────────────────────

if __name__ == "__main__":
    print("=== Generating Puzzle (Medium) ===\n")
    puzzle = generate_puzzle("medium")
    print_board(puzzle)

    print("\n=== Solving Puzzle ===\n")
    solve(puzzle)
    print_board(puzzle)
