# Contributing to your own lab

1. Create a feature branch.
2. Make one small change at a time.
3. Run `python -m pytest -q app/tests` and `ruff check app`.
4. Build the image with `docker build -t task-tracker-api:local ./app`.
5. Open a pull request and inspect the CI results.
6. Merge only after the checks pass.

Keep credentials and local files out of Git. Add screenshots only from runs you performed yourself.
