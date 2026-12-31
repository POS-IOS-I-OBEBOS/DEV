# Game Dev Simulator

**What happens if the artist joins development on day one?** Run a small game studio in Python, replay the same week from a save, or compare staffing decisions across hundreds of simulated years. The engine and command line run on Python 3.10+ without third-party runtime dependencies. The optional Pygame dashboard and interactive menus are in Russian.

[Русский README](README.ru.md) · [Simulation video](docs/DEV-Demo.mp4) · [Raw results](docs/assignment.csv) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)

![The Pygame dashboard after twelve weeks, showing staff, office and actions](docs/office.png)

## Run from a checkout

```sh
git clone https://github.com/POS-IOS-I-OBEBOS/DEV.git
cd DEV
python -m game_dev_simulator.experiment --runs 3
```

On Windows use `py -3` if needed. To install both commands in an active virtual environment, run `python -m pip install .` or `python -m pip install ".[gui]"` for the dashboard.

```sh
studio-sim --weeks 52 --seed 42
studio-compare --runs 100 --format json
```

## Experiment · Assign the artist or leave them idle?

All three employees draw salaries. One team assigns just a programmer and a designer to RPG Dream. The other also assigns the artist. Each pair starts from the same seed. Release timing changes subsequent random draws, so later events can diverge.

| Assigned to development | Median release week | Runs with negative week-end cash | Median final cash |
|---|---:|---:|---:|
| Programmer + designer | 47 | 99 of 100 | 386,245.5 |
| Both + artist | 32 | 90 of 100 | 406,947.5 |

The artist brought the median release forward by 15 weeks. Even then, most runs dipped below zero. This model permits negative cash, charges wages after release and starts no second project. The amounts are game units. This example tests a specific balance configuration, not real studio economics.

Recreate the [200 rows](docs/assignment.csv) with Python 3.12.16 and seeds 0–99. Empty fields mean the event never occurred within the horizon. JSON uses null.

```sh
python -m game_dev_simulator.experiment --seed 0 --runs 100 --weeks 52 > assignment.csv
```

## Use the Python API

```python
from statistics import median
from game_dev_simulator.experiment import compare

rows = list(compare(runs=100, weeks=52, seed=0))
for size in (2, 3):
    team = [r for r in rows if r.assigned == size]
    releases = [r.release_week for r in team if r.release_week is not None]
    print(size, median(releases) if releases else None,
          sum(r.first_negative_week is not None for r in team),
          median(r.end_cash for r in team))
```

## Branch a simulation at a checkpoint

```python
from game_dev_simulator.main import build_default_simulation
from game_dev_simulator.core import GameSimulation

base = build_default_simulation(seed=42)
for _ in range(12):
    base.run_step()
variant = GameSimulation.from_dict(base.to_dict())
variant.studio.projects[0].assigned_employees.append(variant.studio.employees[2])
for sim in (base, variant):
    for _ in range(25):
        sim.run_step()
    print(sim.get_state_summary())
```

Use `save_game` and `load_game` from `game_dev_simulator.save` for JSON files. Each simulation owns its random stream. New saves preserve it. Legacy saves still load but cannot reproduce future random draws from the old session. Pass a seed to the simulation directly instead of using global `random.seed()`. Match Python and simulator versions for reproducible runs.

## Reproduce a year in one command

From the repository root, use Python 3.10+ with no third-party packages. On Windows replace `python` with `py -3` if needed.

```sh
python -m game_dev_simulator.main --weeks 52 --seed 42
```

The default studio starts with three employees and one project. After 52 steps, the calendar points to week 1 of year 2. A sample run on Python 3.12 ended with 287977 cash, reputation 3 and RPG Dream released. These are simulation values. Reuse the same Python and project versions when comparing seeded runs.

## Play

```sh
python -m game_dev_simulator.main
```

Choose 1 to advance, 4 for a report, 5 to save, 6 to load or 0 to quit. The interactive game saves to `save/game_save.json`. Batch runs start fresh and do not overwrite saves.

For the graphical interface install Pygame in your active environment.

```sh
python -m pip install pygame
python -m game_dev_simulator.main --gui
```

## Test

```sh
python -m unittest discover -s game_dev_simulator/tests
```

The entry point tests disable site packages to catch accidental GUI dependencies. To experiment with scoring and revenue, start with `game_dev_simulator/core/balance.py`. The weekly update order lives in `game_dev_simulator/core/simulation.py`.
