"""Interactive LERR-inspired repulsive repositioning demo.

- Prompts for the main robot position and nearby robots.
- Computes repulsive force on the main robot from neighbors that are closer
  than a safety distance and within observation range.
- Moves the main robot along the summed force (scaled) and plots before/after
  with the force direction.
"""
from __future__ import annotations

from math import atan2, cos, hypot, sin
from typing import List, Tuple

import matplotlib.pyplot as plt


Point = Tuple[float, float]


def read_float(prompt: str, default: float | None = None) -> float:
    raw = input(prompt)
    if not raw and default is not None:
        return default
    try:
        return float(raw)
    except ValueError:
        print("Please enter a number.")
        return read_float(prompt, default)


def read_point(prompt: str) -> Point:
    raw = input(prompt)
    parts = raw.replace(",", " ").split()
    if len(parts) != 2:
        print("Please enter two numbers like '1.0 2.0'.")
        return read_point(prompt)
    try:
        return float(parts[0]), float(parts[1])
    except ValueError:
        print("Please enter valid numbers.")
        return read_point(prompt)


def compute_repulsive_force(main: Point, neighbor: Point, d_safe: float, k: float) -> Point:
    dx = main[0] - neighbor[0]
    dy = main[1] - neighbor[1]
    dist = hypot(dx, dy)
    if dist == 0:
        # Avoid division by zero; push directly upward with safe magnitude.
        return 0.0, k * d_safe
    if dist >= d_safe:
        return 0.0, 0.0
    magnitude = k * (d_safe - dist)
    ux, uy = dx / dist, dy / dist
    return magnitude * ux, magnitude * uy


def lerr_step(main: Point, neighbors: List[Point], r_obs: float, d_safe: float, k: float, step_gain: float) -> Tuple[Point, Point]:
    total_fx, total_fy = 0.0, 0.0
    for nb in neighbors:
        if hypot(main[0] - nb[0], main[1] - nb[1]) > r_obs:
            continue
        fx, fy = compute_repulsive_force(main, nb, d_safe, k)
        total_fx += fx
        total_fy += fy
    displacement = (total_fx * step_gain, total_fy * step_gain)
    new_main = (main[0] + displacement[0], main[1] + displacement[1])
    return displacement, new_main


def plot_scene(main: Point, new_main: Point, neighbors: List[Point], r_obs: float, d_safe: float, displacement: Point) -> None:
    fig, ax = plt.subplots(figsize=(6, 6))
    xs, ys = zip(*neighbors) if neighbors else ([], [])
    if neighbors:
        ax.scatter(xs, ys, c="steelblue", label="Neighbors")
    ax.scatter([main[0]], [main[1]], c="crimson", marker="*", s=180, label="Main (old)")
    ax.scatter([new_main[0]], [new_main[1]], c="forestgreen", marker="*", s=180, label="Main (new)")

    # Observation and safety circles for context.
    obs_circle = plt.Circle(main, r_obs, color="gray", fill=False, linestyle="--", alpha=0.4, label="Obs range")
    safe_circle = plt.Circle(main, d_safe, color="orange", fill=False, linestyle=":", alpha=0.6, label="Safe radius")
    ax.add_artist(obs_circle)
    ax.add_artist(safe_circle)

    # Arrow showing displacement direction.
    arrow_dx, arrow_dy = displacement
    ax.arrow(main[0], main[1], arrow_dx, arrow_dy, head_width=0.2, head_length=0.3, color="black", length_includes_head=True)

    ax.set_aspect("equal", adjustable="box")
    ax.legend(loc="upper right")
    ax.grid(True, linestyle=":", alpha=0.6)
    all_x = [main[0], new_main[0]] + list(xs)
    all_y = [main[1], new_main[1]] + list(ys)
    if all_x and all_y:
        pad = max(d_safe, 1.0)
        ax.set_xlim(min(all_x) - pad, max(all_x) + pad)
        ax.set_ylim(min(all_y) - pad, max(all_y) + pad)
    plt.title("LERR Repulsive Step")
    plt.show()


def main() -> None:
    print("LERR-style repulsive repositioning for a main robot")
    print("Press Enter to accept defaults in brackets.")

    r_obs = read_float("Observation range R_obs [10]: ", default=10.0)
    d_safe = read_float("Safety distance d_safe [2]: ", default=2.0)
    k = read_float("Repulsion gain k [1]: ", default=1.0)
    step_gain = read_float("Step gain (movement scale) [0.5]: ", default=0.5)

    main_pos = read_point("Main robot position x y (e.g., 0 0): ")
    n = int(read_float("Number of nearby robots: "))
    neighbors: List[Point] = []
    for i in range(n):
        neighbors.append(read_point(f"Neighbor {i + 1} position x y: "))

    displacement, new_main = lerr_step(main_pos, neighbors, r_obs, d_safe, k, step_gain)
    print(f"Total displacement: ({displacement[0]:.3f}, {displacement[1]:.3f})")
    print(f"New main position: ({new_main[0]:.3f}, {new_main[1]:.3f})")

    plot_scene(main_pos, new_main, neighbors, r_obs, d_safe, displacement)


if __name__ == "__main__":
    main()
