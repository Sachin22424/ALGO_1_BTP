# Visual Coverage Pattern Guide

## 🗺️ How to Read the Coverage Maps

### Legend
- `.` = Uncovered cell (not yet visited by any drone)
- `#` = Covered cell (visited by at least one drone)
- `0` = Drone 0 current position
- `1` = Drone 1 current position

### Coordinate System
```
      Y-axis (vertical)
      ↑
      |
  10  +----------+
      |          |
      |          |
   5  |          |
      |          |
      |          |
   0  +----------+ → X-axis (horizontal)
      0    5    10
```

---

## 📸 Visual Timeline

### Iteration 0: Initial Deployment (26%)
```
+----------+
|...#......|  Row 9 (Top)
|..###.....|
|.##0##....|  ← Drone 0 at (3.5, 7.5)
|..###.....|
|...#......|
|....#.....|
|...###....|
|..##1##...|  ← Drone 1 at (4.5, 2.5)
|...###....|
|....#.....|  Row 0 (Bottom)
+----------+
Col0      Col9
```
**Pattern:** Two separate circular coverage areas
**Strategy:** Drones moved from corners toward center

---

### Iteration 1: Expanding Zones (44%)
```
+----------+
|...#......|
|..###..#..|
|.######1#.|  ← Drone 1 at (7.5, 7.5) - top right
|..########|
|...#.#####|
|....#.#0#.|  ← Drone 0 at (7.5, 4.5) - middle right
|...###.#..|
|..#####...|
|...###....|
|....#.....|
+----------+
```
**Pattern:** Coverage expanding, first overlap occurring
**Strategy:** Drones converging but still covering new areas

---

### Iteration 2: Wide Coverage (63%)
```
+----------+
|...#......|
|..###..#..|
|.########.|  ← Large covered section forming
|..########|
|...#.#####|
|.#..#.###.|
|######.#..|
|#1######..|  ← Drone 1 at (1.5, 2.5) - moved left
|#########.|
|.#..###0##|  ← Drone 0 at (7.5, 0.5) - bottom right
+----------+
```
**Pattern:** Most of grid covered, scattered gaps
**Strategy:** Drones separated again to avoid overlap

---

### Iteration 3: Filling Gaps (77%)
```
+----------+
|...#...###|  ← Top right filling in
|..###.##0#|  ← Drone 0 at (8.5, 8.5)
|.#########|
|.#########|
|####.#####|  ← Small gap in middle
|#1###.###.|  ← Drone 1 at (1.5, 4.5)
|######.#..|
|########..|
|#########.|
|.#..######|  ← Only bottom left has gaps
+----------+
```
**Pattern:** Large connected covered area, few isolated gaps
**Strategy:** Targeting specific uncovered regions

---

### Iteration 4: Strategic Positioning (83%)
```
+----------+
|0###...###|  ← Drone 0 at (0.0, 10.0) - top left corner
|#####.####|
|##1#######|  ← Drone 1 at (2.2, 7.8)
|.#########|  ← One stubborn cell at (0, 6)
|####.#####|  ← Gap at (4, 5)
|#####.####|
|######.#..|  ← Few remaining gaps
|########..|
|#########.|
|.#..######|  ← Bottom left gaps
+----------+
```
**Pattern:** Scattered individual cells remain
**Strategy:** Drones targeting isolated uncovered cells

---

### Iteration 7: Almost Done (96%)
```
+----------+
|##########|  ← Entire top covered
|##########|
|##########|
|.#########|  ← Only 4 cells remain!
|####.#####|  ← Gap at (4, 5)
|#####.####|
|######.###|
|##########|
|##########|
|#0#1######|  ← Both drones at bottom
+----------+
```
**Pattern:** Nearly complete, just corner cells
**Strategy:** Both drones coordinating on remaining cells

---

### Iteration 9: COMPLETE! (100%)
```
+----------+
|##########|  ← All covered!
|##########|
|1#########|  ← Drone 1 at (0.5, 7.5)
|##########|
|##########|
|##########|
|0#########|  ← Drone 0 at (0.5, 3.5)
|##########|
|##########|
|##########|
+----------+
```
**Pattern:** Complete coverage achieved!
**Strategy:** Mission successful!

---

## 🎨 Coverage Progression Animation

```
Iteration 0 → 26%        Iteration 5 → 89%
   ...#......              ##########
   ..###.....              ##########
   .##0##....              ##########
   ..###.....              .#########
   ...#......              ####.#####
   ....#.....              #####.###1
   ...###....              ######.###
   ..##1##...              ##########
   ...###....              ##########
   ....#.....              .#..######

Iteration 2 → 63%        Iteration 9 → 100%
   ...#......              ##########
   ..###..#..              ##########
   .########.              1#########
   ..########              ##########
   ...#.#####              ##########
   .#..#.###.              ##########
   ######.#..              0#########
   #1######..              ##########
   #########.              ##########
   .#..###0##              ##########
```

---

## 🔍 Understanding Coverage Patterns

### Circular Coverage
Each drone has a 2m radius, creating circular coverage:
```
   .###.
  .#####.
  ##D####   D = Drone position
  .#####.
   .###.
```

### Cell-by-Cell Coverage
The 2m radius covers approximately 13 cells:
```
Distance from center (D):
  • Adjacent cells (horizontal/vertical): 1m ✓
  • Diagonal cells: 1.41m ✓
  • 2-step diagonal: 2.24m ✗
  
   . # .
   ##D##
   . # .
```

### Why Gaps Remain
Due to circular coverage on a square grid:
```
Two drones side by side still leave corner gaps:
   .###.###.
  .#####.###.
  ##D####D###
  .#####.###.
   .###.###.
      ↑
   Small gap between circles
```

---

## 🎯 Strategic Movement Patterns

### Phase 1: Expansion (Iterations 0-2)
```
Drones move outward from initial positions
Goal: Maximize area covered quickly

Start:        →        Result:
. . . . .              # # # . .
. D . . .              # # # . .
. . . . .              # # # . .
. . . D .              . . # # #
. . . . .              . . # # #
```

### Phase 2: Coordination (Iterations 3-6)
```
Drones target uncovered regions
Goal: Fill in gaps efficiently

# # # . .              # # # # #
# # # . .    →         # # # # #
# # # . .              # # # # #
. . # # #              # # # # #
. . # # #              . . # # #
```

### Phase 3: Completion (Iterations 7-9)
```
Drones hunt down last cells
Goal: Achieve 100% coverage

# # # # #              # # # # #
# # # # #    →         # # # # #
# # # # #              # # # # #
# # # # #              # # # # #
. . # # #              # # # # #
```

---

## 📊 Coverage Heat Map (Conceptual)

Lighter = covered earlier, Darker = covered later
```
▓▓▓▓▓▓▓▓▓▓  Iterations 8-9 (final cells)
▓▓▓░░░░▓▓▓  Iterations 5-7 (gap filling)
▓▓▓░░░░▓▓▓  Iterations 3-4 (expansion)
▓▓▓░░░░▓▓▓  Iterations 1-2 (initial spread)
▓▓▓▓▓▓▓▓▓▓  Iteration 0 (first coverage)
```

---

## 🎓 Learning Points

### 1. Grid Discretization
- Continuous drone position (e.g., 3.5, 7.5)
- Discrete cell coverage (row 7, col 3)
- Radius check determines which cells covered

### 2. Overlap Management
- Early: drones stay apart (efficiency)
- Late: overlap acceptable (completion)
- Balance between speed and redundancy

### 3. Greedy Algorithm Behavior
- Always chooses immediate best option
- May not be globally optimal
- Fast and effective in practice

### 4. Edge Effects
- Corners and edges covered last
- Circular coverage doesn't fit square grid perfectly
- Requires fine-tuning in final iterations

---

## 🚀 Try Different Configurations

### Larger Coverage Radius
```python
coverage_radius = 3.0  # Instead of 2.0
Result: Fewer iterations (5-7), but more overlap
```

### More Drones
```python
num_drones = 3
Result: Faster coverage (6-8 iterations)
```

### Different Starting Positions
```python
# Start at edges instead of corners
Drone 0: (0, 5)  # Left edge
Drone 1: (10, 5) # Right edge
Result: Different coverage pattern, similar total time
```

---

**🎉 Congratulations! You now understand how the GOMWC algorithm works!**
