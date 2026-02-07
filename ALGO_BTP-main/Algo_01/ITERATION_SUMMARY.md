# Quick Reference: 10x10 Grid Coverage with 2 Drones

## 🎯 Mission Summary

**Configuration:**
- Grid: 10m × 10m (100 cells, 100 m²)
- Drones: 2 (Drone 0 and Drone 1)
- Coverage radius: 2.0m per drone
- Initial positions: Far apart at opposite corners

**Result:** ✅ **100% coverage achieved in 10 iterations**

---

## 📊 Iteration-by-Iteration Breakdown

### Iteration 0: Initial Coverage (26%)
**Positions:**
- Drone 0: (1.0, 1.0) → (3.5, 7.5) - moved 6.96m
- Drone 1: (9.0, 9.0) → (4.5, 2.5) - moved 7.91m

**Coverage:** 26 cells (26%)
- Drone 0 covers: 13 cells
- Drone 1 covers: 13 cells
- Overlap: 0 cells
- **New coverage: +26%**

**What happened:**
- Drones started at opposite corners (bottom-left and top-right)
- Each drone immediately moved toward uncovered areas
- No overlap due to large initial distance

---

### Iteration 1: Expanding Coverage (44%)
**Positions:**
- Drone 0: (3.5, 7.5) → (7.5, 4.5) - moved 5.00m
- Drone 1: (4.5, 2.5) → (7.5, 7.5) - moved 5.83m

**Coverage:** 44 cells (44%)
- Each drone covers: 13 cells
- Overlap: 2 cells (1.81 m²)
- **New coverage: +18%**

**What happened:**
- Drones moved toward center to maximize new coverage
- First overlap detected (2 cells)
- Still efficiently covering new areas

---

### Iteration 2: Filling Gaps (63%)
**Positions:**
- Drone 0: (7.5, 4.5) → (7.5, 0.5) - moved 4.00m
- Drone 1: (7.5, 7.5) → (1.5, 2.5) - moved 7.81m

**Coverage:** 63 cells (63%)
- Overlap: 0 cells
- **New coverage: +19%** (best iteration!)

**What happened:**
- Drones separated to avoid overlap
- Drone 0 moved to bottom edge
- Drone 1 moved to left side
- Maximum efficiency achieved

---

### Iteration 3: Strategic Positioning (77%)
**Positions:**
- Drone 0: (7.5, 0.5) → (8.5, 8.5) - moved 8.06m
- Drone 1: (1.5, 2.5) → (1.5, 4.5) - moved 2.00m

**Coverage:** 77 cells (77%)
- No overlap
- **New coverage: +14%**

**What happened:**
- Drone 0 made large move to top-right
- Drone 1 adjusted position slightly
- Targeting remaining uncovered patches

---

### Iteration 4: Coordinated Coverage (83%)
**Positions:**
- Drone 0: (8.5, 8.5) → (0.0, 10.0) - moved 8.63m
- Drone 1: (1.5, 4.5) → (2.2, 7.8) - moved 3.37m

**Coverage:** 83 cells (83%)
- Overlap: 2 cells (1.50 m²)
- **New coverage: +6%**

**What happened:**
- Diminishing returns setting in
- Drones targeting smaller uncovered areas
- More movement needed for less coverage

---

### Iteration 5: Fine-tuning (89%)
**Positions:**
- Drone 0: (0.0, 10.0) → (9.5, 1.5) - moved 12.75m
- Drone 1: (2.2, 7.8) → (9.5, 4.5) - moved 8.00m

**Coverage:** 89 cells (89%)
- Overlap: 2 cells (1.81 m²)
- **New coverage: +6%**

**What happened:**
- Drones repositioning to cover edges
- Large movements to reach scattered uncovered cells

---

### Iteration 6: Closing In (93%)
**Positions:**
- Drone 0: (9.5, 1.5) → (5.5, 10.0) - moved 9.39m
- Drone 1: (9.5, 4.5) → (5.5, 7.5) - moved 5.00m

**Coverage:** 93 cells (93%)
- Overlap: 4 cells (3.26 m²)
- **New coverage: +4%**

**What happened:**
- Drones working on small uncovered patches
- Increased overlap due to proximity to same target areas

---

### Iteration 7: Almost Complete (96%)
**Positions:**
- Drone 0: (5.5, 10.0) → (1.5, 0.5) - moved 10.31m
- Drone 1: (5.5, 7.5) → (3.5, 0.5) - moved 7.28m

**Coverage:** 96 cells (96%)
- Overlap: 4 cells (4.91 m²)
- **New coverage: +3%**
- **Remaining: 4 cells**

**What happened:**
- Targeting last few uncovered cells
- Both drones moved to bottom area
- High overlap acceptable to finish mission

---

### Iteration 8: Final Push (99%)
**Positions:**
- Drone 0: (1.5, 0.5) → (4.5, 4.5) - moved 5.00m
- Drone 1: (3.5, 0.5) → (6.5, 4.5) - moved 5.00m

**Coverage:** 99 cells (99%)
- Overlap: 5 cells (4.91 m²)
- **New coverage: +3%**
- **Remaining: 1 cell**

**What happened:**
- One stubborn cell remaining
- Drones repositioning for final coverage

---

### Iteration 9: MISSION COMPLETE! (100%)
**Positions:**
- Drone 0: (4.5, 4.5) → (0.5, 3.5) - moved 4.12m
- Drone 1: (6.5, 4.5) → (0.5, 7.5) - moved 6.71m

**Coverage:** 100 cells (100%) ✅
- Overlap: 1 cell
- **New coverage: +1%**
- **Remaining: 0 cells**

**What happened:**
- Final cell covered!
- Mission complete
- Total iterations: 10

---

## 🧮 Coverage Mathematics

### Basic Calculation
```
Coverage % = (Covered Cells / Total Cells) × 100%

Example (Iteration 2):
Coverage % = (63 / 100) × 100% = 63%
```

### Area Calculation
```
Area = Number of Cells × Cell Size²

Covered Area = 63 cells × 1 m² = 63 m²
Total Area = 100 cells × 1 m² = 100 m²
```

### Drone Coverage
```
Theoretical Coverage Area = π × r²
                          = π × 2²
                          = 12.57 m²

Actual Cells Covered ≈ 13 cells (due to grid discretization)
```

### Overlap Area (Circle Intersection)
```
When two drones are close:
- Distance d between drones
- If d > r₁ + r₂: No overlap
- If d < r₁ + r₂: Use lens formula
  
Example: d = 11.31m, r₁ = r₂ = 2m
Since 11.31 > 4, overlap = 0 m²
```

---

## 📈 Key Observations

### Efficiency Pattern
1. **Iterations 0-2:** Rapid coverage (26% → 63%)
   - Large uncovered areas available
   - Minimal overlap
   - Best efficiency

2. **Iterations 3-5:** Moderate growth (63% → 89%)
   - Smaller uncovered patches
   - Strategic positioning needed
   - Decent efficiency

3. **Iterations 6-9:** Diminishing returns (89% → 100%)
   - Individual cells remaining
   - More overlap acceptable
   - Mission completion priority

### Distance Traveled
```
Drone 0 Total: ~77m
Drone 1 Total: ~68m
Combined: ~145m
```

### Coverage Efficiency
```
Best iteration: Iteration 2 (+19%)
Worst iteration: Iteration 9 (+1%)
Average: 10% per iteration
```

---

## 🎯 Why This Strategy Works

1. **Initial Separation:**
   - Starting at opposite corners ensures maximum initial spread
   - No early overlap
   - Each drone can work independently at first

2. **Greedy Selection:**
   - Always choose position with most new coverage
   - Quick to compute
   - Near-optimal results

3. **Overlap Penalty:**
   - Discourages redundant coverage
   - Keeps drones separated when beneficial
   - Allows overlap when necessary (final cells)

4. **Dynamic Coordination:**
   - No fixed flight paths
   - Adapts to coverage progress
   - Handles irregular uncovered patterns

---

## 💡 Key Takeaways

✅ **10 iterations** to complete 100% coverage
✅ **2 drones** working cooperatively
✅ **Minimal overlap** in early stages
✅ **Strategic overlap** in final stages
✅ **Adaptive algorithm** - no predetermined paths
✅ **Simple math** - just grid cells and distances

**The algorithm successfully balances:**
- Speed (finish quickly)
- Efficiency (minimize overlap)
- Completeness (100% coverage)
- Adaptability (handle any grid size)
