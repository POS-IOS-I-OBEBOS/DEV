# Contributing

Reports in Russian and English are welcome. Include your OS, Python version, commit, exact command, expected result and actual output. For simulation bugs include the seed and number of weeks. Remove personal paths and credentials from logs.

Run `python -m unittest discover -s game_dev_simulator/tests` before opening a pull request. Keep the text mode independent of Pygame. For balance changes, compare identical seeds before and after the change and explain the difference. For UI changes include a screenshot and test save/load manually.

## Checks for a pull request

- Run `python -S -m unittest discover -s game_dev_simulator/tests` from the root. The tests must work without site packages.
- For GUI changes install the GUI extra and run `python -m checks.office`. This renders both dashboard tabs offscreen through 52 weeks. Also check keyboard and mouse controls interactively.
- If simulation output changes, run the assignment experiment in the README. Explain whether the impact on release timing and cash is intentional. Recreate the CSV and update both language versions when changing the example.
- For save changes, load an older file, verify employee assignments and compare a resumed run against an uninterrupted run. Use generated fixtures without personal data.
