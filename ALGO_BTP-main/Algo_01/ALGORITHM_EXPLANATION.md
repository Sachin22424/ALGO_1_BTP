# GOMWC Algorithm - Detailed Explanation for 10x10 Grid with 2 Drones

## Overview
This document explains how the **Greedy Overlap-Minimizing Waypoint Coverage (GOMWC)** algorithm works using a simple example: a **10×10 meter grid** with **2 drones**.

---

## 🎯 Problem Statement

**Goal:** Cover the entire 10×10 meter farmland area using 2 autonomous drones with minimal overlap.

**Constraints:**
- Grid size: 10m × 10m = 100 m²
- Cell size: 1m × 1m
- Total cells: 10 × 10 = 100 cells
- Number of drones: 2
- Coverage radius per drone: 2 meters
- Each drone can cover approximately π × 2² ≈ 12.57 m² per position

---

## 📐 Mathematical Foundation

### Area Coverage Calculation

1. **Single Cell Area:**
   ```
   Cell Area = 1m × 1m = 1 m²
   ```

2. **Drone Coverage Area:**
   ```
   Coverage Area = π × r²
   where r = coverage radius = 2m
   Coverage Area = π × 2² ≈ 12.57 m²
   ```

3. **Cells Covered by Drone:**
   - A drone at position (x, y) covers all cells within radius r
   - For each cell center (cx, cy), check distance: √[(x-cx)² + (y-cy)²] ≤ r
   - Approximately 13 cells per drone position (due to circular coverage)

4. **Total Coverage Percentage:**
   ```
   Coverage % = (Covered Cells / Total Cells) × 100%
   Coverage % = (Covered Cells / 100) × 100%
   ```

### Overlap Calculation

When two drones are close enough, their coverage circles intersect.

**Overlap Area Formula (Lens/Vesica Piscis):**

For two circles with radii r₁ and r₂, separated by distance d:

```
If d ≥ r₁ + r₂: Overlap = 0 (no intersection)
If d ≤ |r₁ - r₂|: Overlap = π × min(r₁, r₂)² (one inside other)

Otherwise (partial overlap):
Overlap = r₁² × acos((d² + r₁² - r₂²)/(2×d×r₁))
        + r₂² × acos((d² + r₂² - r₁²)/(2×d×r₂))
        - ½ × √[(-d+r₁+r₂)(d+r₁-r₂)(d-r₁+r₂)(d+r₁+r₂)]
```

**Example:**
- Drone 0 at (1, 1), Drone 1 at (9, 9)
- Distance d = √[(9-1)² + (9-1)²] = √[64 + 64] = √128 ≈ 11.31m
- Since d (11.31m) > r₁ + r₂ (2m + 2m = 4m), there is **NO overlap**

---

## 🤖 Algorithm Steps (Per Iteration)

### Phase 1: Waypoint Selection (Centralized)

For each drone:

1. **Generate Candidate Waypoints:**
   - Grid pattern around current position (±2m steps)
   - Sample uncovered cell centers

2. **Score Each Waypoint:**
   ```
   Score = New_Covered_Cells - λ × Overlap_Cells
   
   where:
   - New_Covered_Cells = number of uncovered cells this waypoint would cover
   - Overlap_Cells = number of cells overlapping with other drones
   - λ = overlap penalty (0.5 by default)
   ```

3. **Select Best Waypoint:**
   - Choose waypoint with highest score
   - Greedy approach: maximize new coverage while minimizing overlap

### Phase 2: Movement

Each drone moves to its selected waypoint.

### Phase 3: Coverage Update

For each drone at position (x, y):
1. Find all cells within radius r
2. Mark these cells as "covered" in the coverage map

### Phase 4: Overlap Resolution (Decentralized)

If overlap between any two drones exceeds threshold (30%):
1. Calculate overlap ratio
2. Push drones apart along the line connecting them
3. Each drone moves 1m in opposite directions

---

## 📊 Iteration-by-Iteration Example

### Initial Setup

```
Grid: 10×10 cells (100 cells total)
Drone 0: Position (1.0, 1.0), Coverage radius 2.0m
Drone 1: Position (9.0, 9.0), Coverage radius 2.0m
```

**Initial Coverage Map:**
```
+----------+
|........1.|  ← Drone 1 at (9, 9) - top right corner
|..........|
|..........|
|..........|
|..........|
|..........|
|..........|
|..........|
|..........|
|.0........|  ← Drone 0 at (1, 1) - bottom left corner
+----------+
```

**Why Start Far Apart?**
- Minimizes initial overlap
- Allows independent coverage of different areas
- Demonstrates drone coordination as they eventually meet

---

### Iteration 0

**Drone Movements:**
- Drone 0: (1.0, 1.0) → Initial coverage around bottom-left
- Drone 1: (9.0, 9.0) → Initial coverage around top-right

**Coverage Calculation:**
- Drone 0 covers cells within 2m radius ≈ 13 cells
- Drone 1 covers cells within 2m radius ≈ 13 cells
- Total: ~26 cells covered
- Coverage: 26/100 = 26%

**Mathematical Detail:**
```
Drone 0 at (1, 1):
- Covers cells with centers at distance ≤ 2m
- Cell (0,0): distance = √[(1-0.5)² + (1-0.5)²] = √0.5 ≈ 0.71m ✓
- Cell (0,1): distance = √[(1-0.5)² + (1-1.5)²] = √0.5 ≈ 0.71m ✓
- Cell (2,2): distance = √[(1-2.5)² + (1-2.5)²] = √4.5 ≈ 2.12m ✗
```

---

### Iteration 1

**Waypoint Selection:**
- Drone 0 evaluates candidates: (1,3), (3,1), (3,3), etc.
- Selects waypoint with most uncovered cells
- Likely moves toward center to maximize new coverage

**Movement Example:**
- Drone 0: (1.0, 1.0) → (3.0, 1.0) [Distance: 2.0m]
- Drone 1: (9.0, 9.0) → (7.0, 9.0) [Distance: 2.0m]

**New Coverage:**
- Each drone adds ~10 new cells (some overlap with previous position)
- Total: ~46 cells covered
- Coverage: 46/100 = 46%
- New coverage this iteration: 20%

---

### Iteration 2-4

**Pattern:**
- Drones move toward uncovered areas
- Gradually fill in the grid
- Maintain optimal spacing (minimal overlap)

**Typical Movement:**
```
Iteration 2: 46% → 62% (+16%)
Iteration 3: 62% → 75% (+13%)
Iteration 4: 75% → 86% (+11%)
```

**Diminishing Returns:**
- Early iterations: large coverage gains
- Later iterations: smaller gains (filling gaps)

---

### Final Iterations

**Coverage Strategy:**
- Drones target remaining uncovered cells
- Fine-tune positions to cover edge cases
- Algorithm detects 100% coverage and terminates

**Completion Example:**
```
Iteration 7: 94% → 98% (+4%)
Iteration 8: 98% → 100% (+2%)

🎉 MISSION COMPLETE! 🎉
```

---

## 🧮 Efficiency Metrics

### Theoretical Minimum Iterations

```
Total area = 100 m²
Coverage per drone = π × 2² ≈ 12.57 m²
Max coverage per iteration (2 drones, no overlap) = 2 × 12.57 ≈ 25.14 m²

Minimum iterations = 100 / 25.14 ≈ 4 iterations
```

**Why More Iterations in Practice?**
1. Overlap between drone positions across iterations
2. Circular coverage doesn't perfectly tile a square grid
3. Edge effects (coverage near boundaries)
4. Greedy algorithm (not globally optimal)

### Actual Performance

Typical: **8-12 iterations** for complete coverage

**Efficiency factors:**
- Initial placement (corners) → requires more moves
- Overlap penalty → reduces redundant coverage
- Waypoint step size → larger steps = faster but less precise

---

## 🎨 Visualization Guide

### Coverage Map Symbols

- `.` = Uncovered cell
- `#` = Covered cell
- `0` = Drone 0 position
- `1` = Drone 1 position

### Reading the Map

```
+----------+
|####1#####|  ← Row 9 (top)
|##########|
|##########|
|##########|
|##########|
|##########|
|##########|
|##########|
|##########|
|0#########|  ← Row 0 (bottom)
+----------+
 ↑        ↑
Col 0   Col 9
```

**Coordinate System:**
- Origin (0,0) at bottom-left
- X-axis increases to the right
- Y-axis increases upward

---

## 🔧 Algorithm Parameters

### Tunable Parameters

1. **Coverage Radius (r):** 2.0m
   - Larger radius → fewer iterations, more overlap
   - Smaller radius → more iterations, better precision

2. **Overlap Penalty (λ):** 0.5
   - Higher penalty → drones stay farther apart
   - Lower penalty → more overlap tolerance

3. **Overlap Threshold:** 0.3 (30%)
   - Triggers overlap resolution
   - Balance between efficiency and redundancy

4. **Waypoint Step:** 2.0m
   - Movement distance per iteration
   - Larger steps → faster but less precise

### Optimization Tips

**Fast Coverage:**
```python
coverage_radius = 2.5m
waypoint_step = 2.5m
overlap_penalty = 0.3
→ 6-8 iterations
```

**Minimal Overlap:**
```python
coverage_radius = 2.0m
waypoint_step = 2.0m
overlap_penalty = 0.8
→ 10-14 iterations
```

---

## 📈 Performance Analysis

### Time Complexity

**Per Iteration:**
- Waypoint generation: O(w) where w = number of candidate waypoints
- Scoring: O(n × w) where n = number of drones
- Coverage update: O(n × c) where c = cells per drone
- Overlap check: O(n²)

**Total:** O(n × w + n²) per iteration

For our example (n=2, w≈50): **very fast!**

### Space Complexity

- Coverage map: O(rows × cols) = O(100) = 100 bytes
- Drone states: O(n) = O(2)
- **Total:** O(rows × cols + n)

---

## 🚀 Running the Simulation

```bash
python3 small.py
```

**Expected Output:**
- Initial configuration details
- Iteration-by-iteration breakdown
- Visual coverage map per iteration
- Real-time statistics and metrics
- Final completion message

---

## 🎓 Key Takeaways

1. **Grid-Based Approach:** Discrete cells simplify coverage tracking
2. **Greedy Selection:** Fast, near-optimal waypoint selection
3. **Overlap Minimization:** Prevents redundant coverage
4. **Mathematical Precision:** Exact area calculations using geometry
5. **Scalability:** Works for any grid size and number of drones

---

## 📚 References

- **Lens Formula:** Circle intersection geometry
- **Greedy Algorithms:** Local optimization for global coverage
- **Multi-Agent Systems:** Decentralized coordination strategies

---

**Author:** GOMWC Algorithm Implementation  
**Date:** December 31, 2025  
**Version:** 1.0
