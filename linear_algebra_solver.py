"""
linear_algebra_solver.py
Custom Linear Algebra Engine for NutriMath
Strictly solves a 4x4 Square System (4x5 Augmented Matrix [A | b]):
  - Phase 1: Gaussian Elimination (Forward Elimination -> Row Echelon Form / REF)
  - Phase 2: Gauss-Jordan Elimination (Backward Elimination -> Reduced Row Echelon Form / RREF)
  - System Consistency Check (Unique Solution, Inconsistent, or Linearly Dependent)
"""


def build_meal_augmented_matrix(
    selected_items,
    ingredient_db,
    ingredient_budget,
    target_calories,
    target_protein,
    target_weight
):
    """
    Constructs a strict 4x5 augmented matrix [A | b] from 4 core ingredients and 4 meal constraints.
    Variables x1, x2, x3, x4 represent 100g serving units of each core ingredient.
    """
    if len(selected_items) != 4:
        raise ValueError("Strictly 4 core ingredients are required to form a 4x4 square system.")

    row_price = [ingredient_db[item]["price"] for item in selected_items] + [float(ingredient_budget)]
    row_cal   = [ingredient_db[item]["calories"] for item in selected_items] + [float(target_calories)]
    row_prot  = [ingredient_db[item]["protein"] for item in selected_items] + [float(target_protein)]
    row_wght  = [100.0 for _ in selected_items] + [float(target_weight)]

    return [row_price, row_cal, row_prot, row_wght]


def format_augmented_matrix(matrix, decimals=2):
    """Formats a 4x5 augmented matrix into a clean aligned string for display."""
    lines = []
    for r in matrix:
        left = "  ".join(f"{(0.0 if abs(val) < 1e-9 else val):8.{decimals}f}" for val in r[:-1])
        right = 0.0 if abs(r[-1]) < 1e-9 else r[-1]
        lines.append(f"[ {left}  | {right:8.{decimals}f} ]")
    return "\n".join(lines)


def solve_rref_with_steps(matrix, decimals=2):
    """
    Solves a 4x5 augmented matrix step-by-step:
      Phase 1: Gaussian Elimination (Forward Elimination -> REF)
      Phase 2: Gauss-Jordan Elimination (Backward Elimination -> RREF)
    """
    A = [row[:] for row in matrix]
    rows = len(A)
    cols = len(A[0])

    initial_steps = [("Initial Augmented Matrix [A | b]", format_augmented_matrix(A, decimals))]
    forward_steps = []
    backward_steps = []

    pivot_positions = []
    pivot_row = 0

    # ==========================================================
    # PHASE 1: GAUSSIAN ELIMINATION (Forward Elimination -> REF)
    # ==========================================================
    for col in range(cols - 1):
        if pivot_row >= rows:
            break

        max_row = max(range(pivot_row, rows), key=lambda r: abs(A[r][col]))
        if abs(A[max_row][col]) < 1e-9:
            continue

        if max_row != pivot_row:
            A[pivot_row], A[max_row] = A[max_row], A[pivot_row]
            forward_steps.append((
                f"Swap R{pivot_row + 1} <-> R{max_row + 1}",
                format_augmented_matrix(A, decimals)
            ))

        pivot_val = A[pivot_row][col]
        if abs(pivot_val - 1.0) > 1e-9:
            A[pivot_row] = [val / pivot_val for val in A[pivot_row]]
            forward_steps.append((
                f"R{pivot_row + 1} -> R{pivot_row + 1} / {pivot_val:.{decimals}f}",
                format_augmented_matrix(A, decimals)
            ))

        for r in range(pivot_row + 1, rows):
            if abs(A[r][col]) > 1e-9:
                factor = A[r][col]
                A[r] = [A[r][c] - factor * A[pivot_row][c] for c in range(cols)]
                sign = "-" if factor > 0 else "+"
                forward_steps.append((
                    f"R{r + 1} -> R{r + 1} {sign} {abs(factor):.{decimals}f} * R{pivot_row + 1}",
                    format_augmented_matrix(A, decimals)
                ))

        pivot_positions.append((pivot_row, col))
        pivot_row += 1

    ref_snapshot = format_augmented_matrix(A, decimals)

    # ==============================================================
    # PHASE 2: GAUSS-JORDAN ELIMINATION (Backward Elimination -> RREF)
    # ==============================================================
    for p_row, p_col in reversed(pivot_positions):
        for r in range(p_row - 1, -1, -1):
            if abs(A[r][p_col]) > 1e-9:
                factor = A[r][p_col]
                A[r] = [A[r][c] - factor * A[p_row][c] for c in range(cols)]
                sign = "-" if factor > 0 else "+"
                backward_steps.append((
                    f"R{r + 1} -> R{r + 1} {sign} {abs(factor):.{decimals}f} * R{p_row + 1}",
                    format_augmented_matrix(A, decimals)
                ))

    # ==============================================================
    # SYSTEM CLASSIFICATION (Unique, Inconsistent, or Dependent)
    # ==============================================================
    status = "unique"
    for r in A:
        if all(abs(val) < 1e-7 for val in r[:-1]):
            if abs(r[-1]) > 1e-7:
                status = "inconsistent"
                break
            else:
                status = "dependent"

    solutions = [A[i][-1] for i in range(rows)] if status == "unique" else []
    if status == "unique" and any(x < -1e-5 for x in solutions):
        status = "negative_portion"

    return {
        "rref_matrix": A,
        "initial_steps": initial_steps,
        "forward_steps": forward_steps,
        "ref_snapshot": ref_snapshot,
        "backward_steps": backward_steps,
        "status": status,
        "solutions": solutions
    }