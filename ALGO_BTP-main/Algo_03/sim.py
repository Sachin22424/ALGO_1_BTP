#!/usr/bin/env python3
"""
Algo_03 Simulation: GOMWC + LERR + δ-Relaxation (Shake)
"""

import math
import random
import time
import copy
from typing import List, Tuple, Optional, Set
import numpy as np

# ==============================================================================
# Helper Classes (Grid, Drone, Snapshot)
# ==============================================================================

class DroneState:
    """Represents the state of a single drone."""
    def __init__(self, drone_id: int, x: float = 0.0, y: float = 0.0, 
                 coverage_radius: float = 5.0):
        self.drone_id = drone_id
        self.x = x
        self.y = y
        self.coverage_radius = coverage_radius
        self.target_waypoint: Optional[Tuple[float, float]] = None

    def get_position(self) -> Tuple[float, float]:
        return (self.x, self.y)

class FarmlandGrid:
    """Represents the farmland as a grid of cells."""
    def __init__(self, width: float, height: float, cell_size: float = 1.0):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.cols = int(width / cell_size)
        self.rows = int(height / cell_size)
        self.coverage_map = np.zeros((self.rows, self.cols), dtype=np.int8)

    def get_cell_center(self, row: int, col: int) -> Tuple[float, float]:
        x = (col + 0.5) * self.cell_size
        y = (row + 0.5) * self.cell_size
        return (x, y)

    def is_covered(self, row: int, col: int) -> bool:
        return self.coverage_map[row, col] == 1

    def mark_covered(self, row: int, col: int):
        if 0 <= row < self.rows and 0 <= col < self.cols:
            self.coverage_map[row, col] = 1

    def get_coverage_percentage(self) -> float:
        total_cells = self.rows * self.cols
        covered_cells = np.sum(self.coverage_map)
        return (covered_cells / total_cells) * 100.0

    def is_fully_covered(self) -> bool:
        return np.all(self.coverage_map == 1)
    
    def get_uncovered_cells(self) -> List[Tuple[int, int]]:
        rows, cols = np.where(self.coverage_map == 0)
        return list(zip(rows, cols))

    def copy(self):
        new_grid = FarmlandGrid(self.width, self.height, self.cell_size)
        new_grid.coverage_map = self.coverage_map.copy()
        return new_grid

class Snapshot:
    """Stores a snapshot of drone positions and grid state."""
    def __init__(self, drones: List[DroneState], grid: FarmlandGrid):
        self.drone_positions = [(d.x, d.y) for d in drones]
        self.coverage_map = grid.coverage_map.copy()

    def restore(self, drones: List[DroneState], grid: FarmlandGrid):
        for d, (x, y) in zip(drones, self.drone_positions):
            d.x, d.y = x, y
        grid.coverage_map = self.coverage_map.copy()

# ==============================================================================
# Simulation Class
# ==============================================================================

class Algo3Simulation:
    def __init__(self, grid: FarmlandGrid, drones: List[DroneState],
                 # Algo 3 Parameters
                 overlap_penalty: float = 0.5,
                 waypoint_step: float = 2.0,
                 delta: float = 2.0,           # Shake magnitude
                 r_obs: float = 10.0,          # LERR Observation range
                 d_safe: float = 3.0,          # LERR Safety distance
                 k_repulsion: float = 0.8,     # LERR Repulsion gain
                 lerr_step_gain: float = 0.1,  # LERR movement scalar
                 shake_trigger_m: int = 3,     # Iterations without gain to trigger shake
                 settle_steps_k: int = 2,      # LERR steps after shake
                 escape_prob: float = 0.05,    # Probability to accept bad shake
                 epsilon_gain: float = 0.5):   # Min coverage gain to be considered progress
        
        self.grid = grid
        self.drones = drones
        
        # GOMWC params
        self.overlap_penalty = overlap_penalty
        self.waypoint_step = waypoint_step

        # Shake & LERR params
        self.delta = delta
        self.r_obs = r_obs
        self.d_safe = d_safe
        self.k_repulsion = k_repulsion
        self.lerr_step_gain = lerr_step_gain
        self.shake_trigger_m = shake_trigger_m
        self.settle_steps_k = settle_steps_k
        self.escape_prob = escape_prob
        self.epsilon_gain = epsilon_gain

        # State tracking
        self.no_gain_counter = 0
        self.best_coverage = 0.0
        self.iteration_count = 0
        self.shake_count = 0
        self.successful_shakes = 0

    # --------------------------------------------------------------------------
    # Core Helpers
    # --------------------------------------------------------------------------
    
    def calculate_distance(self, p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
        return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

    def get_cells_in_radius(self, x: float, y: float, radius: float) -> List[Tuple[int, int]]:
        cells = []
        min_col = max(0, int((x - radius) / self.grid.cell_size))
        max_col = min(self.grid.cols - 1, int((x + radius) / self.grid.cell_size))
        min_row = max(0, int((y - radius) / self.grid.cell_size))
        max_row = min(self.grid.rows - 1, int((y + radius) / self.grid.cell_size))
        
        for row in range(min_row, max_row + 1):
            for col in range(min_col, max_col + 1):
                cx, cy = self.grid.get_cell_center(row, col)
                if math.hypot(x - cx, y - cy) <= radius:
                    cells.append((row, col))
        return cells

    def calculate_overlap_area(self, d1: DroneState, d2: DroneState) -> float:
        """Exact area overlap between two circles."""
        d = self.calculate_distance(d1.get_position(), d2.get_position())
        r1, r2 = d1.coverage_radius, d2.coverage_radius
        if d >= r1 + r2: return 0.0
        if d <= abs(r1 - r2): return math.pi * min(r1, r2)**2
        
        part1 = r1**2 * math.acos((d**2 + r1**2 - r2**2) / (2 * d * r1))
        part2 = r2**2 * math.acos((d**2 + r2**2 - r1**2) / (2 * d * r2))
        part3 = 0.5 * math.sqrt((-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2))
        return part1 + part2 - part3

    def get_total_system_overlap(self) -> float:
        """Sum of pairwise overlaps."""
        total_overlap = 0.0
        for i, d1 in enumerate(self.drones):
            for d2 in self.drones[i+1:]:
                total_overlap += self.calculate_overlap_area(d1, d2)
        return total_overlap

    # --------------------------------------------------------------------------
    # GOMWC Logic
    # --------------------------------------------------------------------------

    def score_waypoint(self, drone: DroneState, wp: Tuple[float, float], 
                       others: List[DroneState]) -> float:
        # 1. New Coverage Score
        radius = drone.coverage_radius
        cells = self.get_cells_in_radius(wp[0], wp[1], radius)
        new_cells = sum(1 for r, c in cells if not self.grid.is_covered(r, c))
        
        # 2. Overlap Penalty
        # Approximate overlap by checking cell intersection with other drones at current positions
        # Note: In a perfect greedy world we'd know others' future positions, but here we use current.
        overlap_count = 0
        my_cells_set = set(cells)
        for other in others:
            other_cells = self.get_cells_in_radius(other.x, other.y, other.coverage_radius)
            overlap_count += len(my_cells_set.intersection(other_cells))
        
        return new_cells - (self.overlap_penalty * overlap_count)

    def select_best_waypoint_gomwc(self, drone: DroneState) -> Tuple[float, float]:
        current_pos = drone.get_position()
        candidates = []
        
        # Grid based candidates around current position
        range_steps = 2
        for dx in np.arange(-self.waypoint_step * range_steps, 
                            self.waypoint_step * range_steps + 0.1, self.waypoint_step):
            for dy in np.arange(-self.waypoint_step * range_steps, 
                                self.waypoint_step * range_steps + 0.1, self.waypoint_step):
                nx, ny = current_pos[0] + dx, current_pos[1] + dy
                if 0 <= nx <= self.grid.width and 0 <= ny <= self.grid.height:
                    candidates.append((nx, ny))
        
        # Also sample some uncovered areas globally
        uncovered = self.grid.get_uncovered_cells()
        if len(uncovered) > 0:
            samples = random.sample(uncovered, min(5, len(uncovered)))
            for r, c in samples:
                candidates.append(self.grid.get_cell_center(r, c))

        # Evaluate
        best_wp = current_pos
        best_score = -float('inf')
        others = [d for d in self.drones if d != drone]
        
        for wp in candidates:
            score = self.score_waypoint(drone, wp, others)
            # Add small distance penalty to prefer closer moves if scores are tied
            dist_penalty = 0.01 * self.calculate_distance(current_pos, wp)
            final_score = score - dist_penalty
            
            if final_score > best_score:
                best_score = final_score
                best_wp = wp
                
        return best_wp

    # --------------------------------------------------------------------------
    # LERR Logic
    # --------------------------------------------------------------------------

    def lerr_repulse_step(self):
        """One step of LERR repulsion."""
        forces = []
        for i, main in enumerate(self.drones):
            fx_total, fy_total = 0.0, 0.0
            for j, other in enumerate(self.drones):
                if i == j: continue
                
                dx = main.x - other.x
                dy = main.y - other.y
                dist = math.hypot(dx, dy)
                
                # Check observation range
                if dist > self.r_obs: continue

                # Compute force
                if dist == 0:
                    # Singular overlap, push random
                    angle = random.uniform(0, 2*math.pi)
                    fx_total += math.cos(angle) * self.k_repulsion * self.d_safe
                    fy_total += math.sin(angle) * self.k_repulsion * self.d_safe
                elif dist < self.d_safe:
                    # Repulsive force
                    mag = self.k_repulsion * (self.d_safe - dist)
                    fx_total += (dx / dist) * mag
                    fy_total += (dy / dist) * mag
            
            forces.append((fx_total, fy_total))

        # Apply forces
        for drone, (fx, fy) in zip(self.drones, forces):
            # Move
            drone.x += fx * self.lerr_step_gain
            drone.y += fy * self.lerr_step_gain
            # Clamp
            drone.x = max(0, min(drone.x, self.grid.width))
            drone.y = max(0, min(drone.y, self.grid.height))

    def lerr_settle(self, steps: int):
        for _ in range(steps):
            self.lerr_repulse_step()

    # --------------------------------------------------------------------------
    # Shake Logic
    # --------------------------------------------------------------------------

    def shake_all_drones(self):
        """Simultaneous bounded perturbation."""
        for drone in self.drones:
            # Continuous jitter within [-delta, delta]
            dx = random.uniform(-self.delta, self.delta)
            dy = random.uniform(-self.delta, self.delta)
            
            drone.x = max(0, min(drone.x + dx, self.grid.width))
            drone.y = max(0, min(drone.y + dy, self.grid.height))

    # --------------------------------------------------------------------------
    # Main Loop Step
    # --------------------------------------------------------------------------

    def step(self):
        self.iteration_count += 1
        return_msg = ""

        # 1. GOMWC Waypoint Selection
        for drone in self.drones:
            drone.target_waypoint = self.select_best_waypoint_gomwc(drone)

        # 2. Move to Waypoints
        for drone in self.drones:
            if drone.target_waypoint:
                drone.x, drone.y = drone.target_waypoint

        # 3. Update Coverage
        old_coverage = self.grid.get_coverage_percentage()
        self.update_coverage_map()
        current_coverage = self.grid.get_coverage_percentage()
        gain = current_coverage - self.best_coverage

        # 4. LERR Settle (Routine maintenance)
        self.lerr_settle(steps=1)  # Light settle every step
        
        # Check progress
        if gain > self.epsilon_gain:
            self.best_coverage = current_coverage
            self.no_gain_counter = 0
            return_msg = f"  > GOMWC Progress: +{gain:.2f}%"
        else:
            self.no_gain_counter += 1
            return_msg = f"  > Stagnated ({self.no_gain_counter}/{self.shake_trigger_m})"

        # 5. Shake Logic (if stuck)
        if self.no_gain_counter >= self.shake_trigger_m:
            return_msg += f"\n  >>> SHAKE TRIGGERED (Attempt {self.shake_count+1})"
            self.shake_count += 1
            
            # Create Snapshot
            snapshot = Snapshot(self.drones, self.grid)
            old_overlap = self.get_total_system_overlap()
            
            # Action: Shake -> Settle
            self.shake_all_drones()
            self.lerr_settle(steps=self.settle_steps_k)
            
            # Measure new state
            self.update_coverage_map()
            new_cov = self.grid.get_coverage_percentage()
            new_overlap = self.get_total_system_overlap()
            
            # Acceptance Criteria: Improvement in coverage OR Reduction in overlap
            # Also allow small probability escape
            
            is_improvement = (new_cov > self.best_coverage + self.epsilon_gain)
            is_overlap_better = (new_overlap < old_overlap * 0.9) # 10% reduction
            dice_roll = random.random()
            
            if is_improvement:
                self.best_coverage = new_cov
                self.no_gain_counter = 0
                self.successful_shakes += 1
                return_msg += f" -> ACCEPTED (Coverage Gain: {new_cov - old_coverage:.2f}%)"
            elif is_overlap_better:
                # Accept overlap reduction even if no coverage gain, helps future steps
                self.no_gain_counter = 0 # Reset counter to give it chance to work
                # But don't update best_coverage since it didn't increase
                return_msg += f" -> ACCEPTED (Overlap Reduced: {old_overlap:.2f} -> {new_overlap:.2f})"
            elif dice_roll < self.escape_prob:
                self.no_gain_counter = 0
                return_msg += f" -> ACCEPTED (Probabilistic Escape)"
            else:
                # REVERT
                snapshot.restore(self.drones, self.grid)
                return_msg += " -> REVERTED (No improvement)"

        return return_msg

    def update_coverage_map(self):
        for drone in self.drones:
            cells = self.get_cells_in_radius(drone.x, drone.y, drone.coverage_radius)
            for r, c in cells:
                self.grid.mark_covered(r, c)

# ==============================================================================
# Main Execution
# ==============================================================================

def run_simulation():
    # Setup
    WIDTH, HEIGHT = 50.0, 50.0
    NUM_DRONES = 3
    RADIUS = 5.0
    MAX_ITERS = 100
    
    grid = FarmlandGrid(WIDTH, HEIGHT, cell_size=1.0)
    drones = []
    
    # Initialize drones at bottom
    spacing = WIDTH / (NUM_DRONES + 1)
    for i in range(NUM_DRONES):
        drones.append(DroneState(i, x=spacing*(i+1), y=2.0, coverage_radius=RADIUS))

    sim = Algo3Simulation(
        grid=grid, 
        drones=drones,
        delta=4.0,           # Shake magnitude
        shake_trigger_m=3,   # Trigger after 3 bad steps
        settle_steps_k=3     # Settle strength
    )

    print(f"Starting Algo 3 Simulation: {NUM_DRONES} Drones, {WIDTH}x{HEIGHT} Grid")
    print("-" * 60)

    for i in range(MAX_ITERS):
        print(f"Iteration {i+1}: ", end="")
        
        msg = sim.step()
        
        cov = sim.grid.get_coverage_percentage()
        print(f"Cov: {cov:.2f}%")
        if msg:
            print(msg)
        
        if sim.grid.is_fully_covered():
            print("\nMISSION COMPLETE!")
            break

    print("-" * 60)
    print(f"Final Coverage: {sim.grid.get_coverage_percentage():.2f}%")
    print(f"Total Shakes: {sim.shake_count}")
    print(f"Successful Shakes: {sim.successful_shakes}")

if __name__ == "__main__":
    run_simulation()
