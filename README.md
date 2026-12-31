# Game Dev Simulator

Run an indie studio one week at a time. Hire a team, assign projects and see how salaries, market trends and random events affect a release. The text menu and the optional Pygame dashboard are in Russian. The JSON interface uses English keys.

[Русская инструкция](README.ru.md) · [Contributing](CONTRIBUTING.md) · [14-second simulation demo](docs/DEV-Demo.mp4) · [MIT](LICENSE)

## Reproduce a year in one command

From the repository root, use Python 3.10+ with no third-party packages. On Windows replace `python` with `py -3` if needed.

```sh
python -m game_dev_simulator.main --weeks 52 --seed 42
```

The default studio starts with three employees and one project. After 52 steps, the calendar points to week 1 of year 2. A sample run on Python 3.12 ended with 287977 cash, reputation 3 and RPG Dream released. These are simulation values. Reuse the same Python and project versions when comparing seeded runs.

## Compare runs in Python

```python
import json
import subprocess
import sys

for seed in range(5):
    report = subprocess.check_output([
        sys.executable, "-m", "game_dev_simulator.main",
        "--weeks", "52", "--seed", str(seed),
    ])
    state = json.loads(report)
    print(seed, state["cash"], state["finished_projects"])
```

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
