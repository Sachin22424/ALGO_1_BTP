# Final algorithm: GOMWC + LERR + δ-Relaxation (Shake)

## 1 — Overview (one-sentence)

Run greedy coverage waypoint selection (GOMWC) every step, fix local overlaps using LERR repulsive settling, and *periodically* or *when stuck* run a simultaneous bounded perturbation (δ-shake) across drones to escape local packing minima; optionally call a centralized δ-relaxation solver if decentralized shaking fails.

---

## 2 — Inputs / Output

**Inputs**

* `grid` (FarmlandGrid): rows × cols with `is_covered(row,col)` and `mark_covered`.
* `drones` list of `DroneState` objects, each with `x, y, coverage_radius`.
* `Γ` (motion primitives): set/list of allowed small moves (e.g., stay, N, S, E, W, NE,... or continuous jitter).
* `δ` (float): relaxation radius for shake (meters or grid units).
* `overlap_penalty` λ (float), `overlap_threshold` (float), `waypoint_step` (float).
* `shake_params`: frequency or triggers (M, T), shake magnitude (δ), `shake_settle_steps` K, acceptance rule.
* `central_solver` (optional): function wrapper to run centralized δ-relaxation (SMT/ILP) on a local region.

**Outputs**

* Final drone positions and coverage map with all covered cells (or best-effort if mission aborted/time budget).

---

## 3 — Key parameters (recommended defaults)

* `δ = 1.0` (one cell / 1 m). Try 1–3 initially. (Kundu found δ ≈ 3 often sufficient in facility experiments.) 
* `overlap_penalty λ = 0.5` (as you already use).
* `waypoint_step = 2.0` (your current candidate spacing).
* `shake_trigger_M = 3` (if no coverage gain ≥ ε for 3 iterations).
* `shake_settle_steps K = 2` (run LERR 2 steps after shaking).
* `acceptance`: accept if `covered_cells↑` OR `overlap↓` by > α%; otherwise revert with small probability p (e.g., p = 0.05).

---

## 4 — High-level flow

1. While mission not complete:

   1. For each drone run GOMWC waypoint selection → pick `target_waypoint`.
   2. Move all drones to their chosen waypoints.
   3. Update coverage map.
   4. Run LERR overlap check & decentralized push-apart (settle).
   5. If coverage improved → continue.
   6. If no progress for `M` iterations → run `shake_step(δ)` (simultaneous small motions) → run `K` LERR settle iterations → accept if improves (else revert or accept probabilistically).
   7. If `shake` fails X times → call `centralized_relaxation(U, δ)` on the leftover uncovered region (optional heavy step).
2. End.

---

## 5 — Motion primitives

Model `Γδ` (the motion primitives used during shake) as discrete small moves:

* Option A (grid moves): `[(0,0), (±1,0), (0,±1), (±1,±1)]` scaled by `δ` or `waypoint_step`.
* Option B (continuous jitter): sample `dx,dy` uniformly in `[-δ, δ]`.
  Use primitives that are valid in your occupancy grid.

The professor’s point: **use motion primitives instead of computing exact force magnitudes**. Think of δ as maximum primitive magnitude.

---

## 6 — Pseudocode (detailed, Python-style)

```python
# -- Helper: snapshot/restore positions --
class Snapshot:
    def __init__(self, drones, coverage_map):
        self.drone_positions = [(d.x, d.y) for d in drones]
        self.coverage = coverage_map.copy()  # e.g., numpy copy

    def restore(self, drones, grid):
        for d, (x,y) in zip(drones, self.drone_positions):
            d.x, d.y = x, y
        grid.coverage_map = self.coverage.copy()

# -- Shake step: simultaneous bounded perturbation --
def shake_step(drones, delta, motion_primitives=None, grid=None):
    # motion_primitives optional: list of (dx,dy). If None use continuous jitter.
    perturbations = []
    for d in drones:
        if motion_primitives:
            dx, dy = random.choice(motion_primitives)
        else:
            dx = random.uniform(-delta, delta)
            dy = random.uniform(-delta, delta)
        # clamp to grid bounds
        newx = max(0, min(d.x + dx, grid.width))
        newy = max(0, min(d.y + dy, grid.height))
        perturbations.append((newx, newy))

    # Apply simultaneously
    for d, (nx, ny) in zip(drones, perturbations):
        d.x, d.y = nx, ny

# -- LERR settle: run local repulsive steps multiple times
def lerr_settle(drones, grid, r_obs, d_safe, k, alpha, settle_steps=2):
    for _ in range(settle_steps):
        moved = set()
        # event-driven: collect actives if needed; simple synchronous update here
        new_positions = []
        for d in drones:
            total_fx, total_fy = 0.0, 0.0
            for other in drones:
                if other is d: continue
                dx = d.x - other.x
                dy = d.y - other.y
                dist = math.hypot(dx, dy)
                if dist <= 1e-6:  # tiny break
                    # small arbitrary push
                    ux, uy = 1.0, 0.0
                    magnitude = k * (d_safe - 0.0)
                elif dist < d_safe and dist <= r_obs:
                    ux, uy = dx/dist, dy/dist
                    magnitude = k * (d_safe - dist)
                else:
                    ux, uy = 0.0, 0.0
                    magnitude = 0.0
                total_fx += magnitude * ux
                total_fy += magnitude * uy
            # apply alpha scaling
            new_positions.append((max(0,min(d.x + alpha*total_fx, grid.width)),
                                  max(0,min(d.y + alpha*total_fy, grid.height))))
        # commit
        for d, (nx, ny) in zip(drones, new_positions):
            d.x, d.y = nx, ny

# -- Main loop: GOMWC + LERR + Shake
def coverage_main_loop(grid, drones, params):
    iter = 0
    no_gain_counter = 0
    shake_failures = 0
    best_coverage = grid.get_coverage_percentage()

    while not grid.is_fully_covered():
        # Phase 1: GOMWC greedy waypoint selection (existing code)
        for d in drones:
            d.target_waypoint = select_best_waypoint(d, drones, grid, params)

        # Phase 2: Move drones to targets
        for d in drones:
            if d.target_waypoint:
                d.x, d.y = d.target_waypoint

        # Phase 3: Update coverage
        update_coverage(grid, drones)

        # Phase 4: LERR settle (decentralized overlap resolution)
        lerr_settle(drones, grid, params.r_obs, params.d_safe, params.k, params.alpha, settle_steps=params.K_settle)

        # Evaluate progress
        coverage = grid.get_coverage_percentage()
        if coverage > best_coverage + params.epsilon:
            best_coverage = coverage
            no_gain_counter = 0
            shake_failures = 0
        else:
            no_gain_counter += 1

        # If stuck -> try shake
        if no_gain_counter >= params.shake_trigger_M:
            snap = Snapshot(drones, grid.coverage_map)
            shake_step(drones, params.delta, motion_primitives=params.motion_primitives, grid=grid)
            lerr_settle(drones, grid, params.r_obs, params.d_safe, params.k, params.alpha, settle_steps=params.K_settle)

            # Recompute coverage
            update_coverage(grid, drones)
            new_coverage = grid.get_coverage_percentage()
            overlap_new = compute_total_overlap(drones)  # helper
            overlap_old = compute_total_overlap_from_snapshot(snap.drone_positions, snap.coverage, grid) # optional

            # Acceptance rule: prefer coverage increase, else overlap decrease
            if new_coverage > best_coverage + params.epsilon or overlap_new < overlap_old - params.overlap_acceptance_delta:
                best_coverage = max(best_coverage, new_coverage)
                no_gain_counter = 0
                shake_failures = 0
            else:
                # revert unless accept probabilistically
                if random.random() < params.shake_escape_prob:
                    # accept (escape local minima)
                    best_coverage = max(best_coverage, new_coverage)
                    no_gain_counter = 0
                    shake_failures += 1
                else:
                    # revert
                    snap.restore(drones, grid)
                    shake_failures += 1

            # if many shake failures, fall back to centralized solver (optional)
            if shake_failures >= params.central_trigger_limit and params.central_solver:
                U = grid.get_uncovered_cells()
                success = params.central_solver(U, grid, drones, delta=params.delta)
                if success:
                    # assume solver set new drone positions & grid
                    update_coverage(grid, drones)
                    best_coverage = grid.get_coverage_percentage()
                    no_gain_counter = 0
                    shake_failures = 0

        iter += 1
        if iter > params.max_iters:
            break
```

---

## 7 — Explanation of main additions

* **shake_step**: simultaneously perturbs *all* drones by ≤ δ. This is the algorithmic “shake” he described: small simultaneous repositioning resembling shaking a jar. This is intentionally magnitude-agnostic; it simply moves each drone by a small allowed primitive. 

* **lerr_settle**: run a few LERR repulsive updates after shake so neighbors settle with vector-summed correction. That prevents collisions and smooths the perturbation. See LERR README examples. 

* **Acceptance rules**: only keep a shake if it helps (coverage↑ or overlap↓), else revert — or allow small probability acceptance to escape local minima (simulated annealing style).

* **centralized_relaxation (optional)**: if multiple shake attempts fail, call an offline/localized centralized solver that searches for a simultaneous reposition of a subset of drones to cover the remaining region, allowing positions to be within `L^δ` neighborhoods (the δ-relaxation idea from Kundu’s Algorithm III.2). This is heavier (SMT/ILP) and optional. 

---

## 8 — Complexity and performance notes

* A single GOMWC step complexity ≈ `O(D * C)` where D = number of drones, C = candidate waypoints per drone (you already have this).
* LERR settle per step is `O(D^2)` in straightforward pairwise implementation; you can optimize by spatial hashing (k-d tree) to reduce to `O(D log D + num_interactions)`.
* `shake_step` is cheap (O(D)), followed by a few LERR iterations.
* Centralized solver complexity depends on SMT/ILP and region size; trigger it rarely.

---

## 9 — Tuning tips (practical)

1. **δ**: Start at 1 cell. If shakes rarely help, increase δ to 2–3. Watch for temporary coverage loss. 
2. **K_settle** (LERR settle steps): 1–3 is usually enough. Too many wastes time. 
3. **shake_trigger_M**: 2–4 (trigger shake after 2–4 stagnant iterations).
4. **shake_escape_prob**: 0.01–0.1 to allow rare uphill moves.
5. **central_trigger_limit**: 2–3 shake failures before heavy central solver.

---

## 10 — Metrics to log (for experiments / report)

* Coverage% per iteration (plot).
* Overlap area per iteration.
* Number of shake attempts and acceptance ratio.
* Centralized-solver calls and success ratio.
* Time per iteration, total runtime.
* "Jar-pebbles effect": number of *extra* previously-uncoverable cells covered after a successful shake (measure immediately before/after shake).

---

## 11 — How to present this in your report (one-paragraph summary)

> We augment the Greedy Overlap-Minimizing Waypoint Coverage (GOMWC) algorithm with a lightweight δ-relaxation “shake” and a LERR-style decentralized settling step. When the greedy routine stagnates, all drones simultaneously apply small bounded motion primitives (magnitude ≤ δ) — akin to shaking a jar of pebbles — then perform a few LERR repulsion updates to settle. We accept the rearrangement only if coverage increases or overlap decreases (else revert or accept with small probability). If many shakes fail, we optionally run a localized centralized δ-relaxation solver to jointly reassign positions. This hybrid approach preserves greedy efficiency while escaping local packing minima and is directly inspired by Kundu’s δ-relaxation idea and the jar/pebbles intuition from the meeting.

---

## 12 — Useful implementation hints (mapping to your repo)

* Add `shake_step` and `lerr_settle` functions alongside `select_best_waypoint`.
* Add `Snapshot` functionality to roll back shakes.
* Expose `params.delta`, `shake_trigger_M`, and `central_solver` in your `GOMWCAlgorithm` initializer.
* Log the metrics above for ablation studies.

---
