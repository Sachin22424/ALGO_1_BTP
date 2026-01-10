# Localized Event-Driven Repulsive Repositioning (LERR)

## Overview
Localized Event-Driven Repulsive Repositioning (LERR) is a fully decentralized multi-robot coordination algorithm designed for large environments where robots have limited observation ranges.

Robots react only to local changes such as the addition or removal of nearby robots. These local reactions propagate through neighboring robots in a ripple-like manner, while distant robots remain unaffected.

---

## Core Idea (Simple Explanation)
- Each robot can observe only within a limited range.
- There is no global controller or global map.
- When a robot is added or removed:
  - Only nearby robots respond.
  - Robots reposition slightly to avoid collision or overlap.
  - This repositioning propagates locally like a ripple.
- Robots outside the sensing range continue their task normally.

---

## Why LERR?
- Highly scalable
- No global communication
- Realistic for swarm and multi-robot systems
- Naturally handles robot addition and removal

---

## System Model

### Environment
- Large 2D workspace
- Represented as a grid for simulation

### Robots
Each robot has:
- Position (x, y)
- Observation range (R_obs)
- Safety distance (d_safe)
- Coverage radius (R_cov)

---

## Supported Events
1. Robot Addition
2. Robot Removal

Both events are handled using the same mechanism.

---

## Algorithm Flow
1. Detect local change
2. Apply repulsive repositioning
3. Propagate the effect to neighbors
4. Stop when safe spacing is restored

---

## Complete Pseudocode

```
INITIALIZE robots with safe spacing
INITIALIZE environment grid

WHILE system is running:

    IF robot is added OR robot is removed:

        event_position ← position of change
        ACTIVE ← ∅

        FOR each robot r_i:
            IF distance(r_i, event_position) ≤ R_obs:
                ADD r_i to ACTIVE

        WHILE ACTIVE is not empty:

            SELECT one robot r_i from ACTIVE
            REMOVE r_i from ACTIVE

            total_force ← (0, 0)

            FOR each neighbor r_j within R_obs:
                IF distance(r_i, r_j) < d_safe:
                    COMPUTE repulsive force F_ij
                    total_force ← total_force + F_ij

            IF total_force ≠ (0, 0):
                UPDATE position of r_i using:
                    p_i ← p_i + α * total_force

            FOR each neighbor r_k within R_obs of r_i:
                IF r_k has NOT moved in this event:
                    ADD r_k to ACTIVE

    ELSE:
        FOLLOW normal coverage / task execution

```

---

## Repulsion Rule

If two robots are too close:

```
If d_ij < d_safe:
    F_ij = k * (d_safe - d_ij) * direction_away
Else:
    F_ij = 0
```


## Key Advantages Over Older Algorithms

| Feature | Older Approach | LERR |
|-------|---------------|------|
| Control | Centralized | Decentralized |
| Awareness | Global | Local |
| Scalability | Medium | High |
| Event Handling | Replanning | Natural propagation |
| Realism | Moderate | High |

---

## One-Line Summary
LERR enables scalable and realistic multi-robot coordination using local observation and repulsive interactions without requiring global replanning.