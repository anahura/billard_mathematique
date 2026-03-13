# Projet PhyNum — Copilot Instructions

## Project overview

Computational physics project simulating billiard dynamics in Python. The code computes particle trajectories inside bounded domains (starting with a rectangle), tracks wall collisions, and builds Poincaré sections (curvilinear abscissa _s_ vs incidence angle _θ_).

## Tech stack

- **Language**: Python 3
- **Dependencies**: NumPy, Matplotlib
- **No build step** — run scripts directly with `python <file>.py`

## Conventions

- **Language**: All comments, docstrings, and variable descriptions are written in **French**.
- **Units**: Angles in radians, lengths in arbitrary units.
- **Velocity convention**: Velocity vectors are always **normalized** (unit speed).
- **Coordinate system**: Origin at bottom-left corner; _x_ rightward, _y_ upward.
- **Curvilinear abscissa _s_**: Measured counter-clockwise from (0,0) along the perimeter.

## Architecture

| File | Role |
|---|---|
| `premier_code.py` | Core simulation: collision detection, reflection, Poincaré section computation for rectangular billiards |

### Key functions (`premier_code.py`)

- `next_collision_rect(pos, vel, a, b)` — Finds the next wall hit (time + wall ID)
- `reflect(vel, wall)` — Specular reflection off a named wall
- `boundary_param_and_angle(pos, vel, a, b)` — Converts impact point + velocity → _(s, θ)_ for Poincaré section
- `simulate_billiard_rect(x0, y0, theta0, a, b, n_bounces)` — Full trajectory + Poincaré data

## Numerical practices

- Use a small `eps` tolerance (≈1e-12) for collision time comparisons to avoid self-intersection.
- Always re-normalize velocity after reflection to prevent floating-point drift.
- Boundary identification uses a tolerance of ≈1e-9.

## When adding new billiard geometries

1. Implement a geometry-specific `next_collision_<shape>` function.
2. Implement the corresponding `reflect` logic (normals depend on the shape).
3. Adapt `boundary_param_and_angle` for the new perimeter parametrization.
4. Keep the same return signature as the rectangular versions so `simulate_billiard_*` stays consistent.

## Running

```bash
python premier_code.py
```
