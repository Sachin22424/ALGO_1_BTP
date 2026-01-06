# 📚 Documentation Index

## Overview
This folder contains a complete simulation of the **GOMWC (Greedy Overlap-Minimizing Waypoint Coverage)** algorithm demonstrating drone-based farmland coverage using a **10×10 meter grid** with **2 drones**.

---

## 📄 Files in This Project

### 1. `small.py` - Main Implementation
**Purpose:** Python implementation of the GOMWC algorithm

**Key Features:**
- 10×10 grid (100 cells, 1m × 1m each)
- 2 drones with 2m coverage radius
- Initial positions: opposite corners (1,1) and (9,9)
- Detailed iteration-by-iteration output
- Visual coverage maps
- Real-time statistics

**How to Run:**
```bash
python3 small.py
```

**Output:**
- Drone positions and movements
- Coverage statistics (cells covered, percentage, etc.)
- Visual grid showing coverage progress
- Mathematical explanations
- Overlap calculations

---

### 2. `ALGORITHM_EXPLANATION.md` - Detailed Theory
**Purpose:** Comprehensive explanation of how the algorithm works

**Contents:**
- Problem statement and goals
- Mathematical foundations
  - Area coverage calculations
  - Overlap formulas (circle intersection)
  - Grid discretization
- Algorithm phases (4 steps per iteration)
- Iteration-by-iteration example
- Efficiency metrics
- Performance analysis
- Parameter tuning guide

**Best For:** Understanding the theory and mathematics behind the algorithm

---

### 3. `ITERATION_SUMMARY.md` - Quick Reference
**Purpose:** Condensed summary of what happens in each iteration

**Contents:**
- Mission summary (configuration and results)
- Detailed breakdown of all 10 iterations
  - Drone positions and movements
  - Coverage statistics
  - What happened and why
- Coverage mathematics with examples
- Key observations and patterns
- Efficiency analysis
- Strategy explanation

**Best For:** Quick lookup of specific iteration details

---

### 4. `VISUAL_GUIDE.md` - Visual Walkthrough
**Purpose:** Visual representation of coverage progression

**Contents:**
- How to read coverage maps
- Coordinate system explanation
- Visual timeline (all iterations shown)
- Coverage progression animation
- Understanding coverage patterns
- Strategic movement patterns
- Coverage heat map
- Learning points
- Configuration variations

**Best For:** Understanding the visual progression and patterns

---

### 5. `README_INDEX.md` - This File
**Purpose:** Navigation guide for all documentation

---

## 🎯 Quick Start Guide

### New to This Project?
1. **Run the simulation first:**
   ```bash
   python3 small.py
   ```
   Watch the output and observe the coverage maps

2. **Read VISUAL_GUIDE.md**
   Understand what you're seeing in the output

3. **Read ITERATION_SUMMARY.md**
   Get detailed breakdown of each iteration

4. **Read ALGORITHM_EXPLANATION.md**
   Learn the theory and mathematics

### Want to Modify?
- Edit `small.py` 
- Change parameters in the `run_simulation_test()` function:
  ```python
  grid = FarmlandGrid(width=10.0, height=10.0)  # Grid size
  coverage_radius=2.0  # Drone coverage radius
  waypoint_step=2.0    # Movement distance
  overlap_penalty=0.5  # Overlap penalty (λ)
  ```

---

## 🧮 Key Numbers

### Configuration
- **Grid:** 10m × 10m = 100 m²
- **Cells:** 10 × 10 = 100 cells
- **Drones:** 2
- **Coverage radius:** 2.0 meters
- **Cell size:** 1.0m × 1.0m

### Results
- **Total iterations:** 10
- **Coverage achieved:** 100%
- **Initial coverage:** 26% (Iteration 0)
- **Best iteration:** +19% (Iteration 2)
- **Final iteration:** +1% (Iteration 9)

### Drone Statistics
- **Drone 0 total distance:** ~77 meters
- **Drone 1 total distance:** ~68 meters
- **Combined distance:** ~145 meters

---

## 📖 Understanding the Algorithm

### The Problem
Cover an entire 10×10 meter farmland area using 2 autonomous drones, minimizing overlap and maximizing efficiency.

### The Solution
**Greedy Overlap-Minimizing Waypoint Coverage (GOMWC)**

### How It Works (4 Phases per Iteration)

1. **Waypoint Selection** (Centralized)
   - Generate candidate waypoints
   - Score each: `Score = New_Cells - λ × Overlap_Cells`
   - Select best waypoint (greedy choice)

2. **Movement** (Decentralized)
   - Each drone moves to selected waypoint

3. **Coverage Update** (Centralized)
   - Mark all cells within radius as covered

4. **Overlap Resolution** (Decentralized)
   - If overlap > threshold: push drones apart

### Key Features
✅ Fast computation (greedy algorithm)  
✅ Minimal overlap (penalty-based selection)  
✅ Complete coverage (100% guaranteed*)  
✅ Scalable (works with any grid size)  
✅ Adaptive (no fixed paths)  

*Given sufficient iterations

---

## 🎨 Visual Example

### Iteration 0 (26%)
```
+----------+
|...#......|  Drone 1 started at (9,9)
|..###.....|  moved to (4.5, 2.5)
|.##0##....|  Drone 0 at (3.5, 7.5)
|..###.....|  
|...#......|  26 cells covered
|....#.....|  74 cells remain
|...###....|
|..##1##...|
|...###....|
|....#.....|
+----------+
```

### Iteration 9 (100%) ✅
```
+----------+
|##########|  All 100 cells
|##########|  covered!
|1#########|  Mission complete
|##########|  in 10 iterations
|##########|
|##########|
|0#########|
|##########|
|##########|
|##########|
+----------+
```

---

## 🔧 Customization Examples

### Example 1: Larger Grid
```python
grid = FarmlandGrid(width=20.0, height=20.0, cell_size=1.0)
# 20×20 = 400 cells, expect ~25-30 iterations
```

### Example 2: More Drones
```python
num_drones = 4
# Faster coverage, expect ~6-8 iterations for 10×10
```

### Example 3: Larger Coverage Radius
```python
coverage_radius = 3.0  # Instead of 2.0
# Each drone covers ~28 cells instead of ~13
# Expect ~5-7 iterations
```

### Example 4: Different Starting Positions
```python
# Instead of opposite corners:
drone0 = DroneState(drone_id=0, x=0.0, y=5.0)  # Left edge
drone1 = DroneState(drone_id=1, x=10.0, y=5.0) # Right edge
```

---

## 📚 Learning Path

### Beginner Level
1. Run `small.py` and observe output
2. Read coverage maps in terminal
3. Follow drone movements iteration by iteration
4. Understand coverage percentage calculations

### Intermediate Level
1. Read `VISUAL_GUIDE.md` for patterns
2. Understand greedy selection strategy
3. Learn overlap calculations
4. Experiment with different parameters

### Advanced Level
1. Read `ALGORITHM_EXPLANATION.md` for theory
2. Understand mathematical formulas
3. Analyze time/space complexity
4. Modify algorithm for optimization

---

## 🎓 Key Concepts Explained

### 1. Grid Discretization
**Continuous space → Discrete cells**
- Drones move in continuous space (e.g., position 3.7, 8.2)
- Coverage tracked in discrete cells (e.g., cell [3][8])
- Each cell = 1m × 1m

### 2. Coverage Calculation
**How many cells does a drone cover?**
```
For each cell center (cx, cy):
  distance = √[(drone_x - cx)² + (drone_y - cy)²]
  if distance ≤ radius:
    mark cell as covered
```

### 3. Greedy Algorithm
**Always pick the best immediate option**
- Not globally optimal
- Fast to compute
- Good results in practice

### 4. Overlap Penalty
**Balance efficiency and coverage**
```
Score = New_Coverage - λ × Overlap
λ = 0: Don't care about overlap
λ = 1: Overlap is as bad as missing coverage
λ = 0.5: Overlap is half as bad (default)
```

---

## 🚀 Next Steps

### Experiment
- Try different grid sizes
- Change number of drones
- Adjust coverage radius
- Modify overlap penalty

### Extend
- Add obstacles to the grid
- Implement battery constraints
- Add charging stations
- Create visualization with matplotlib

### Optimize
- Compare with other algorithms
- Measure actual vs theoretical coverage
- Analyze convergence rate
- Test edge cases

---

## 📊 Performance Metrics

### Theoretical vs Actual

**Theoretical Minimum:**
```
Coverage per drone = π × 2² ≈ 12.57 m²
2 drones, no overlap = 25.14 m²/iteration
Minimum iterations = 100 / 25.14 ≈ 4 iterations
```

**Actual Performance:**
```
Achieved: 10 iterations
Reason: Overlap + edge effects + grid discretization
Efficiency: 40% of theoretical minimum
```

### Coverage Rate
```
Average: 10% per iteration
Best: 19% (Iteration 2)
Worst: 1% (Iteration 9)
```

### Movement Efficiency
```
Total distance traveled: ~145m
Direct path would be: ~100m (covering perimeter)
Efficiency: ~69% of optimal path
```

---

## 🎯 Success Criteria

✅ **100% Coverage:** All 100 cells covered  
✅ **Reasonable Time:** Completed in 10 iterations  
✅ **Minimal Overlap:** Low overlap in early iterations  
✅ **Adaptive Behavior:** Drones coordinate without central control  
✅ **No Collisions:** Drones maintain safe distances  

---

## 🐛 Troubleshooting

### Issue: Simulation doesn't complete
**Solution:** Increase max_iterations in code

### Issue: Too much overlap
**Solution:** Increase overlap_penalty parameter

### Issue: Slow coverage
**Solution:** Increase waypoint_step or coverage_radius

### Issue: Drones move too far
**Solution:** Decrease waypoint_step parameter

---

## 📞 Algorithm Parameters Reference

| Parameter | Default | Description | Effect |
|-----------|---------|-------------|--------|
| `grid_width` | 10.0 | Grid width in meters | Larger = more iterations |
| `grid_height` | 10.0 | Grid height in meters | Larger = more iterations |
| `num_drones` | 2 | Number of drones | More = faster coverage |
| `coverage_radius` | 2.0 | Coverage radius in meters | Larger = fewer iterations |
| `overlap_penalty` | 0.5 | Penalty for overlap (λ) | Higher = less overlap |
| `overlap_threshold` | 0.3 | Max overlap before correction | Lower = stricter separation |
| `waypoint_step` | 2.0 | Movement distance per iteration | Larger = faster but less precise |
| `cell_size` | 1.0 | Grid cell size in meters | Smaller = more detail |

---

## 🎉 Conclusion

This simulation demonstrates a practical multi-agent coverage algorithm that:
- **Works:** Achieves 100% coverage
- **Is Efficient:** Minimizes overlap
- **Is Fast:** Completes in reasonable time
- **Is Scalable:** Works with any configuration
- **Is Understandable:** Clear visualization and documentation

**Perfect for learning about:**
- Multi-agent systems
- Path planning
- Coverage algorithms
- Greedy algorithms
- Computational geometry

---

**Happy Learning! 🚁📊**

For questions or modifications, edit the Python code and experiment with different parameters!
