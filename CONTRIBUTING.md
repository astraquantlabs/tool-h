# Contributing

1. Open an issue describing the defect or proposed defensive capability.
2. Keep changes focused and explain security and privacy impact.
3. Add tests for new behavior and regression tests for fixes.
4. Run `python -m pytest`, `python -m ruff check .`, and `python -m compileall -q src tests`.
5. Never commit secrets, real passwords, private scan output, or generated reports.

Features must be local-first, validate untrusted input, set network timeouts, and avoid logging sensitive values. Do not add exploitation, stealth, credential collection, or persistence functionality.
