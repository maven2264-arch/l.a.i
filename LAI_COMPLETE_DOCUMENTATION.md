# LAI Complete Documentation

## Project Overview

LAI is a persistent autonomous AI runtime built in Python (May 2026). It simulates a real-life city world called "Aster City" with a layered autonomous architecture: perception, memory, emotion, decision making, missions, learning, reflection, social reasoning, and personality/self-model.

The runtime supports two identity profiles:
- `LAI` (primary profile)
- `BAI` (alternative profile)

It also includes local device control, browser interaction, game-environment bridging, and a self-improving always-on behavior model.

## Current Status

The project is now in a cleaner, stabilization phase. Key subsystems are implemented and the board is optimized for smoother runtime operation.

## How To Run

Recommended entry:
- Double-click `Open_LAI.cmd`
- Or launch `index.hta`

Manual commands:
- `python -m LAI.main --profile lai --always-on`
- `python -m LAI.main --profile lai --always-on --max-cycles 100`
- `python -m LAI.main --profile bai --always-on`

Dashboard:
- Open `http://127.0.0.1:8765`

## Stability & Validation

The core stability fixes include:
- explicit garbage collection every 5 cycles
- slower cycle timing from 0.35s to 1.5s
- reduced dashboard refresh rate from 2.5s to 5s
- trimmed live feed and access log sizes
- tighter memory caps for agent state

### Testing

Quick tests:
- `python -m LAI.main --profile lai --always-on --max-cycles 30`
- `python -m LAI.main --profile lai --always-on --max-cycles 100`
- `python life_test.py` for extended operation

Success indicators:
- no crashes
- stable memory usage
- smooth dashboard updates
- responsive chat interactions

## Core Features

- **Autonomy**: always-on mission selection, background self-development, curiosity-driven learning
- **Dashboard**: live status board, chat access, environment visualization, runtime health metrics
- **Device Control**: app launch, URL navigation, search actions, local automation capability
- **Learning Metrics**: knowledge thirst, learning efficiency, learning velocity, meta-learning index
- **Profile Support**: separate LAI and BAI profiles with distinct runtime state

## Recent Fixes

### Stability Fixes
- Garbage collection integrated in `LAI/core/agent.py`
- Cycle interval increased in `LAI/config/settings.py`
- Dashboard refresh interval lowered in `index.html`
- Snapshot trimming and memory limit enforcement

### UI Cleanup
- `index.html` simplified to core status, chat, scene viewer, and perception output
- removed unused dashboard panels and extra smart-mode visuals
- board now focuses on runtime readiness and essential metrics

## Key Files

- `LAI/main.py`
- `LAI/core/agent.py`
- `LAI/core/lifecycle.py`
- `LAI/config/settings.py`
- `LAI/server/live_monitor_server.py`
- `LAI/environment/world_simulator.py`
- `LAI/memory/memory_store.py`
- `LAI/personality/self_model.py`
- `LAI/tests/test_life_simulation.py`
- `LAI/tests/test_human_facets.py`
- `index.html`
- `index.hta`
- `Open_LAI.cmd`
- `Open_BAI.cmd`

## Notes

This document consolidates all root-level Markdown content into one single file and keeps the workspace cleaner. Root documentation has been merged and old report files are removed.
