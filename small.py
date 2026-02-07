#!/usr/bin/env python3
"""
Greedy Overlap-Minimizing Waypoint Coverage (GOMWC) Algorithm
for Multi-Drone Farmland Coverage in ROS Gazebo

Based on CCSO (Centralized Charging Station Optimization) approach
"""

import rospy
import numpy as np
from geometry_msgs.msg import PoseStamped, Twist
from nav_msgs.msg import Odometry
from std_msgs.msg import Bool
import math
from typing import List, Tuple, Optional


class DroneState:
    """Represents the state of a single drone."""
    
    def __init__(self, drone_id: int, x: float = 0.0, y: float = 0.0, 
                 altitude: float = 10.0, coverage_radius: float = 5.0):
        self.drone_id = drone_id
        self.x = x
        self.y = y
        self.altitude = altitude
        self.coverage_radius = coverage_radius
        self.target_waypoint = None
        
    def get_position(self) -> Tuple[float, float]:
        return (self.x, self.y)
    
    def set_position(self, x: float, y: float):
        self.x = x
        self.y = y


class FarmlandGrid:
    """Represents the farmland as a grid of cells."""
    
    def __init__(self, width: float, height: float, cell_size: float = 1.0):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        
        # Calculate grid dimensions
        self.cols = int(width / cell_size)
        self.rows = int(height / cell_size)
        
        # Initialize coverage map: 0 = uncovered, 1 = covered
        self.coverage_map = np.zeros((self.rows, self.cols), dtype=np.int8)
        
    def get_cell_center(self, row: int, col: int) -> Tuple[float, float]:
        """Get the world coordinates of a cell center."""
        x = (col + 0.5) * self.cell_size
        y = (row + 0.5) * self.cell_size
        return (x, y)
    
    def get_cell_index(self, x: float, y: float) -> Tuple[int, int]:
        """Convert world coordinates to grid indices."""
        col = int(x / self.cell_size)
        row = int(y / self.cell_size)
        col = max(0, min(col, self.cols - 1))
        row = max(0, min(row, self.rows - 1))
        return (row, col)
    
    def is_covered(self, row: int, col: int) -> bool:
        """Check if a cell is covered."""
        return self.coverage_map[row, col] == 1
    
    def mark_covered(self, row: int, col: int):
        """Mark a cell as covered."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            self.coverage_map[row, col] = 1
    
    def get_coverage_percentage(self) -> float:
        """Calculate the percentage of covered cells."""
        total_cells = self.rows * self.cols
        covered_cells = np.sum(self.coverage_map)
        return (covered_cells / total_cells) * 100.0
    
    def is_fully_covered(self) -> bool:
        """Check if all cells are covered."""
        return np.all(self.coverage_map == 1)
    
    def get_uncovered_cells(self) -> List[Tuple[int, int]]:
        """Get list of uncovered cell indices."""
        uncovered = []
        for row in range(self.rows):
            for col in range(self.cols):
                if self.coverage_map[row, col] == 0:
                    uncovered.append((row, col))
        return uncovered

    def print_coverage_map(self):
        """Print coverage map to stdout (. = uncovered, # = covered)."""
        print("\nCoverage Map (. = uncovered, # = covered):")
        print("+" + "-" * self.cols + "+")
        for row in range(self.rows - 1, -1, -1):  # Print top to bottom
            line = "|"
            for col in range(self.cols):
                line += "#" if self.coverage_map[row, col] == 1 else "."
            line += "|"
            print(line)
        print("+" + "-" * self.cols + "+")


class GOMWCAlgorithm:
    """
    Greedy Overlap-Minimizing Waypoint Coverage Algorithm
    
    Implements centralized waypoint selection with decentralized overlap correction.
    """
    
    def __init__(self, grid: FarmlandGrid, drones: List[DroneState],
                 overlap_penalty: float = 0.5, overlap_threshold: float = 0.3,
                 waypoint_step: float = 2.0):
        """
        Initialize the GOMWC algorithm.
        
        Args:
            grid: The farmland grid to cover
            drones: List of drone states
            overlap_penalty: Lambda value for penalizing overlap (0.0 - 1.0)
            overlap_threshold: Maximum allowed overlap ratio before correction
            waypoint_step: Step size for generating candidate waypoints
        """
        self.grid = grid
        self.drones = drones
        self.overlap_penalty = overlap_penalty  # λ in the formula
        self.overlap_threshold = overlap_threshold
        self.waypoint_step = waypoint_step
        
    def calculate_distance(self, p1: Tuple[float, float], 
                          p2: Tuple[float, float]) -> float:
        """Calculate Euclidean distance between two points."""
        return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)
    
    def get_cells_in_coverage(self, x: float, y: float, 
                              radius: float) -> List[Tuple[int, int]]:
        """Get all grid cells within coverage radius of a position."""
        cells = []
        
        # Determine bounding box in grid coordinates
        min_col = max(0, int((x - radius) / self.grid.cell_size))
        max_col = min(self.grid.cols - 1, int((x + radius) / self.grid.cell_size))
        min_row = max(0, int((y - radius) / self.grid.cell_size))
        max_row = min(self.grid.rows - 1, int((y + radius) / self.grid.cell_size))
        
        for row in range(min_row, max_row + 1):
            for col in range(min_col, max_col + 1):
                cell_center = self.grid.get_cell_center(row, col)
                if self.calculate_distance((x, y), cell_center) <= radius:
                    cells.append((row, col))
        
        return cells
    
    def calculate_new_coverage(self, x: float, y: float, 
                               radius: float) -> int:
        """Calculate how many new (uncovered) cells would be covered."""
        cells = self.get_cells_in_coverage(x, y, radius)
        new_count = 0
        for row, col in cells:
            if not self.grid.is_covered(row, col):
                new_count += 1
        return new_count
    
    def calculate_overlap_area(self, drone1: DroneState, 
                               drone2: DroneState) -> float:
        """
        Calculate the overlap area between two drone coverage circles.
        Uses the lens (vesica piscis) intersection formula.
        """
        d = self.calculate_distance(drone1.get_position(), drone2.get_position())
        r1 = drone1.coverage_radius
        r2 = drone2.coverage_radius
        
        # No overlap
        if d >= r1 + r2:
            return 0.0
        
        # One circle inside the other
        if d <= abs(r1 - r2):
            return math.pi * min(r1, r2)**2
        
        # Partial overlap - lens formula
        part1 = r1**2 * math.acos((d**2 + r1**2 - r2**2) / (2 * d * r1))
        part2 = r2**2 * math.acos((d**2 + r2**2 - r1**2) / (2 * d * r2))
        part3 = 0.5 * math.sqrt((-d + r1 + r2) * (d + r1 - r2) * 
                                 (d - r1 + r2) * (d + r1 + r2))
        
        return part1 + part2 - part3
    
    def calculate_overlap_cells(self, drone: DroneState, 
                                other_drones: List[DroneState],
                                waypoint: Tuple[float, float]) -> int:
        """
        Calculate how many cells at a waypoint would overlap with other drones.
        """
        my_cells = set(self.get_cells_in_coverage(
            waypoint[0], waypoint[1], drone.coverage_radius))
        
        overlap_count = 0
        for other in other_drones:
            if other.drone_id != drone.drone_id:
                other_cells = set(self.get_cells_in_coverage(
                    other.x, other.y, other.coverage_radius))
                overlap_count += len(my_cells.intersection(other_cells))
        
        return overlap_count
    
    def generate_candidate_waypoints(self, drone: DroneState) -> List[Tuple[float, float]]:
        """Generate candidate waypoints around the drone's current position."""
        candidates = []
        current_x, current_y = drone.get_position()
        
        # Generate waypoints in a grid pattern around current position
        for dx in np.arange(-self.waypoint_step * 2, self.waypoint_step * 2 + 0.1, 
                           self.waypoint_step):
            for dy in np.arange(-self.waypoint_step * 2, self.waypoint_step * 2 + 0.1, 
                               self.waypoint_step):
                new_x = current_x + dx
                new_y = current_y + dy
                
                # Check if within grid bounds
                if 0 <= new_x <= self.grid.width and 0 <= new_y <= self.grid.height:
                    candidates.append((new_x, new_y))
        
        # Also add waypoints towards uncovered areas
        uncovered = self.grid.get_uncovered_cells()
        if uncovered:
            # Sample some uncovered cells as potential targets
            sample_size = min(10, len(uncovered))
            indices = np.random.choice(len(uncovered), sample_size, replace=False)
            for idx in indices:
                row, col = uncovered[idx]
                cell_center = self.grid.get_cell_center(row, col)
                candidates.append(cell_center)
        
        return candidates
    
    def score_waypoint(self, drone: DroneState, waypoint: Tuple[float, float],
                       other_drones: List[DroneState]) -> float:
        """
        Score a waypoint based on new coverage and overlap penalty.
        
        Score = New_Covered_Cells - λ × Overlap_Cells
        """
        new_coverage = self.calculate_new_coverage(
            waypoint[0], waypoint[1], drone.coverage_radius)
        overlap_cells = self.calculate_overlap_cells(drone, other_drones, waypoint)
        
        score = new_coverage - self.overlap_penalty * overlap_cells
        return score
    
    def select_best_waypoint(self, drone: DroneState) -> Optional[Tuple[float, float]]:
        """Select the best waypoint for a drone using greedy approach."""
        candidates = self.generate_candidate_waypoints(drone)
        other_drones = [d for d in self.drones if d.drone_id != drone.drone_id]
        
        best_waypoint = None
        best_score = float('-inf')
        
        for waypoint in candidates:
            score = self.score_waypoint(drone, waypoint, other_drones)
            if score > best_score:
                best_score = score
                best_waypoint = waypoint
        
        return best_waypoint
    
    def check_and_resolve_overlap(self):
        """
        Decentralized overlap resolution.
        If overlap between any two drones exceeds threshold, move them apart.
        """
        for i, drone1 in enumerate(self.drones):
            for drone2 in self.drones[i+1:]:
                overlap_area = self.calculate_overlap_area(drone1, drone2)
                max_overlap = math.pi * min(drone1.coverage_radius, 
                                           drone2.coverage_radius)**2
                
                if max_overlap > 0:
                    overlap_ratio = overlap_area / max_overlap
                    
                    if overlap_ratio > self.overlap_threshold:
                        # Move drones apart
                        self._push_drones_apart(drone1, drone2)
    
    def _push_drones_apart(self, drone1: DroneState, drone2: DroneState):
        """Push two drones apart to reduce overlap."""
        dx = drone2.x - drone1.x
        dy = drone2.y - drone1.y
        dist = math.sqrt(dx**2 + dy**2)
        
        if dist < 0.01:  # Avoid division by zero
            dx, dy = 1.0, 0.0
            dist = 1.0
        
        # Normalize direction
        dx /= dist
        dy /= dist
        
        # Move each drone in opposite directions
        push_distance = self.waypoint_step * 0.5
        
        new_x1 = drone1.x - dx * push_distance
        new_y1 = drone1.y - dy * push_distance
        new_x2 = drone2.x + dx * push_distance
        new_y2 = drone2.y + dy * push_distance
        
        # Clamp to grid bounds
        drone1.x = max(0, min(new_x1, self.grid.width))
        drone1.y = max(0, min(new_y1, self.grid.height))
        drone2.x = max(0, min(new_x2, self.grid.width))
        drone2.y = max(0, min(new_y2, self.grid.height))
    
    def update_coverage(self):
        """Update the coverage map based on current drone positions."""
        for drone in self.drones:
            cells = self.get_cells_in_coverage(drone.x, drone.y, 
                                               drone.coverage_radius)
            for row, col in cells:
                self.grid.mark_covered(row, col)
    
    def step(self) -> bool:
        """
        Execute one step of the GOMWC algorithm.
        
        Returns:
            True if mission is complete (all cells covered), False otherwise.
        """
        if self.grid.is_fully_covered():
            return True
        
        # Phase 1: Centralized waypoint selection for each drone
        for drone in self.drones:
            best_waypoint = self.select_best_waypoint(drone)
            if best_waypoint:
                drone.target_waypoint = best_waypoint
        
        # Phase 2: Move drones to selected waypoints
        for drone in self.drones:
            if drone.target_waypoint:
                drone.x, drone.y = drone.target_waypoint
        
        # Phase 3: Update coverage map
        self.update_coverage()
        
        # Phase 4: Decentralized overlap resolution
        self.check_and_resolve_overlap()
        
        return self.grid.is_fully_covered()


class GOMWCROSNode:
    """
    ROS Node wrapper for the GOMWC algorithm.
    Interfaces with Gazebo simulation.
    """
    
    def __init__(self, num_drones: int = 3, grid_width: float = 50.0,
                 grid_height: float = 50.0, coverage_radius: float = 5.0):
        """
        Initialize the ROS node.
        
        Args:
            num_drones: Number of drones in the simulation
            grid_width: Width of the farmland in meters
            grid_height: Height of the farmland in meters
            coverage_radius: Coverage radius of each drone
        """
        rospy.init_node('gomwc_coverage_node', anonymous=True)
        
        # Initialize grid and drones
        self.grid = FarmlandGrid(grid_width, grid_height, cell_size=1.0)
        self.drones = []
        
        # Spacing for initial drone positions
        spacing = grid_width / (num_drones + 1)
        
        for i in range(num_drones):
            drone = DroneState(
                drone_id=i,
                x=spacing * (i + 1),
                y=5.0,  # Start near the bottom
                altitude=10.0,
                coverage_radius=coverage_radius
            )
            self.drones.append(drone)
        
        # Initialize algorithm
        self.algorithm = GOMWCAlgorithm(
            grid=self.grid,
            drones=self.drones,
            overlap_penalty=0.5,
            overlap_threshold=0.3,
            waypoint_step=coverage_radius * 0.8
        )
        
        # ROS Publishers - one for each drone
        self.pose_publishers = {}
        for drone in self.drones:
            topic = f'/drone_{drone.drone_id}/mavros/setpoint_position/local'
            self.pose_publishers[drone.drone_id] = rospy.Publisher(
                topic, PoseStamped, queue_size=10)
        
        # ROS Subscribers - for drone odometry
        self.odom_subscribers = {}
        for drone in self.drones:
            topic = f'/drone_{drone.drone_id}/mavros/local_position/pose'
            self.odom_subscribers[drone.drone_id] = rospy.Subscriber(
                topic, PoseStamped, 
                lambda msg, d=drone: self._odom_callback(msg, d))
        
        # Mission status publisher
        self.mission_complete_pub = rospy.Publisher(
            '/coverage/mission_complete', Bool, queue_size=10)
        
        # Control rate
        self.rate = rospy.Rate(1.0)  # 1 Hz for algorithm updates
        
        rospy.loginfo("GOMWC Coverage Node initialized")
        rospy.loginfo(f"Grid: {grid_width}x{grid_height}m, "
                     f"Drones: {num_drones}, Radius: {coverage_radius}m")
    
    def _odom_callback(self, msg: PoseStamped, drone: DroneState):
        """Update drone position from odometry."""
        drone.x = msg.pose.position.x
        drone.y = msg.pose.position.y
    
    def publish_waypoint(self, drone: DroneState):
        """Publish waypoint command for a drone."""
        if drone.target_waypoint is None:
            return
        
        pose = PoseStamped()
        pose.header.stamp = rospy.Time.now()
        pose.header.frame_id = "map"
        pose.pose.position.x = drone.target_waypoint[0]
        pose.pose.position.y = drone.target_waypoint[1]
        pose.pose.position.z = drone.altitude
        pose.pose.orientation.w = 1.0
        
        self.pose_publishers[drone.drone_id].publish(pose)
    
    def run(self):
        """Main loop for the coverage mission."""
        rospy.loginfo("Starting coverage mission...")
        
        iteration = 0
        while not rospy.is_shutdown():
            # Execute one step of the algorithm
            mission_complete = self.algorithm.step()
            
            # Publish waypoints for all drones
            for drone in self.drones:
                self.publish_waypoint(drone)
            
            # Log progress
            coverage = self.grid.get_coverage_percentage()
            rospy.loginfo(f"Iteration {iteration}: Coverage = {coverage:.1f}%")
            
            # Publish mission status
            status = Bool()
            status.data = mission_complete
            self.mission_complete_pub.publish(status)
            
            if mission_complete:
                rospy.loginfo("Mission complete! Full coverage achieved.")
                break
            
            iteration += 1
            self.rate.sleep()
        
        rospy.loginfo("Coverage mission ended.")


# ============================================================================
# Standalone testing (without ROS)
# ============================================================================

def run_simulation_test():
    """Run a standalone simulation to test the algorithm."""
    print("=" * 80)
    print(" " * 20 + "GOMWC ALGORITHM - DETAILED SIMULATION")
    print("=" * 80)
    
    # Create 10x10 grid
    grid = FarmlandGrid(width=10.0, height=10.0, cell_size=1.0)
    print(f"\n📐 Grid Configuration:")
    print(f"   • Grid Size: {grid.cols} x {grid.rows} cells")
    print(f"   • Cell Size: {grid.cell_size}m x {grid.cell_size}m")
    print(f"   • Total Area: {grid.width * grid.height} m²")
    print(f"   • Total Cells: {grid.rows * grid.cols}")
    
    # Create 2 drones positioned far apart (opposite corners)
    num_drones = 2
    drones = []
    
    # Drone 0: Bottom-left corner
    drone0 = DroneState(drone_id=0, x=1.0, y=1.0, coverage_radius=2.0)
    drones.append(drone0)
    
    # Drone 1: Top-right corner
    drone1 = DroneState(drone_id=1, x=9.0, y=9.0, coverage_radius=2.0)
    drones.append(drone1)
    
    print(f"\n🚁 Drone Configuration:")
    for drone in drones:
        coverage_area = math.pi * drone.coverage_radius**2
        print(f"   • Drone {drone.drone_id}: Position ({drone.x}, {drone.y}), "
              f"Radius {drone.coverage_radius}m, Coverage Area {coverage_area:.2f} m²")
    
    # Initialize algorithm
    algorithm = GOMWCAlgorithm(
        grid=grid,
        drones=drones,
        overlap_penalty=0.5,
        overlap_threshold=0.3,
        waypoint_step=2.0
    )
    
    print("\n" + "=" * 80)
    print(" " * 30 + "STARTING SIMULATION")
    print("=" * 80)
    
    max_iterations = 50
    prev_coverage = 0.0
    
    for iteration in range(max_iterations):
        print(f"\n{'▼' * 80}")
        print(f"{'█' * 30} ITERATION {iteration} {'█' * (48 - len(str(iteration)))}")
        print(f"{'▼' * 80}")
        
        # Store previous positions
        prev_positions = [(d.x, d.y) for d in drones]
        
        # Run one step
        complete = algorithm.step()
        
        # Calculate coverage metrics
        coverage = grid.get_coverage_percentage()
        covered_cells = np.sum(grid.coverage_map)
        new_coverage = coverage - prev_coverage
        
        # Print drone movements
        print(f"\n📍 Drone Movements:")
        for i, drone in enumerate(drones):
            old_pos = prev_positions[i]
            distance = math.sqrt((drone.x - old_pos[0])**2 + (drone.y - old_pos[1])**2)
            print(f"   Drone {drone.drone_id}: ({old_pos[0]:.1f}, {old_pos[1]:.1f}) "
                  f"→ ({drone.x:.1f}, {drone.y:.1f}) [Distance: {distance:.2f}m]")
        
        # Calculate coverage for each drone
        print(f"\n📊 Coverage Analysis:")
        for drone in drones:
            cells = algorithm.get_cells_in_coverage(drone.x, drone.y, drone.coverage_radius)
            covered_by_drone = sum(1 for r, c in cells if grid.is_covered(r, c))
            coverage_area = len(cells)
            print(f"   Drone {drone.drone_id}: Covers {coverage_area} cells, "
                  f"New cells this iteration: {coverage_area - covered_by_drone}")
        
        # Calculate overlap
        if len(drones) > 1:
            overlap_area = algorithm.calculate_overlap_area(drones[0], drones[1])
            overlap_cells = algorithm.calculate_overlap_cells(drones[0], drones[1:], 
                                                             (drones[0].x, drones[0].y))
            print(f"   Overlap: {overlap_area:.2f} m² ({overlap_cells} cells)")
        
        print(f"\n📈 Coverage Statistics:")
        print(f"   • Covered Cells: {covered_cells}/{grid.rows * grid.cols}")
        print(f"   • Total Coverage: {coverage:.2f}%")
        print(f"   • New Coverage this Iteration: {new_coverage:.2f}%")
        print(f"   • Remaining Cells: {grid.rows * grid.cols - covered_cells}")
        
        # Print grid with drone positions
        print(f"\n🗺️  Coverage Map (Legend: . = uncovered, # = covered, 0/1 = drone position):")
        print("+" + "-" * grid.cols + "+")
        for row in range(grid.rows - 1, -1, -1):  # Print top to bottom
            line = "|"
            for col in range(grid.cols):
                # Check if any drone is in this cell
                drone_here = None
                for drone in drones:
                    drone_row, drone_col = grid.get_cell_index(drone.x, drone.y)
                    if drone_row == row and drone_col == col:
                        drone_here = drone.drone_id
                        break
                
                if drone_here is not None:
                    line += str(drone_here)
                elif grid.coverage_map[row, col] == 1:
                    line += "#"
                else:
                    line += "."
            line += "|"
            print(line)
        print("+" + "-" * grid.cols + "+")
        
        # Area calculation explanation
        print(f"\n🧮 Area Calculation (Mathematical Explanation):")
        print(f"   Each cell = {grid.cell_size}m × {grid.cell_size}m = {grid.cell_size**2} m²")
        print(f"   Covered cells = {covered_cells}")
        print(f"   Covered area = {covered_cells} cells × {grid.cell_size**2} m²/cell = {covered_cells * grid.cell_size**2} m²")
        print(f"   Total area = {grid.rows * grid.cols} m²")
        print(f"   Coverage percentage = ({covered_cells}/{grid.rows * grid.cols}) × 100% = {coverage:.2f}%")
        
        prev_coverage = coverage
        
        if complete:
            print("\n" + "=" * 80)
            print(f"{'🎉' * 5} MISSION COMPLETE IN {iteration + 1} ITERATIONS! {'🎉' * 5}")
            print("=" * 80)
            break
    else:
        print("\n" + "=" * 80)
        print(f"Max iterations reached. Final Coverage: {coverage:.2f}%")
        print("=" * 80)
    
    return grid.get_coverage_percentage()


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--ros':
        # Run with ROS
        try:
            node = GOMWCROSNode(
                num_drones=3,
                grid_width=50.0,
                grid_height=50.0,
                coverage_radius=5.0
            )
            node.run()
        except rospy.ROSInterruptException:
            pass
    else:
        # Run standalone simulation test
        run_simulation_test()
