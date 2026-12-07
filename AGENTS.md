# Repository `ai-operations-manager-public`: Public AOM Corpus & MCP Server (`X3`, `public-oss`)

Public open-source repository (`public-oss`) hosting the read-only AI Operations Manager (AOM) English method corpus (`corpus/`), HTML reader and MCP server (`aom/`), operation contracts and schemas (`contracts/`, `schemas/`), and client skill (`skills/operations-manager/`). Global runtime rules (`X2`) and FPF admission (`T0–T3`) retain priority and are not duplicated here.

## Scope & Key Entry Points
- `corpus/` & `selections/` — published guides (`OM.G01–G16`), patterns, causal models, trade-offs, cases, and bibliography (`package-manifest.json`).
- `aom/`, `contracts/`, `schemas/` — SQLite FTS5 store, library/search engine, HTTP/MCP server, and JSON schemas (`requirements-serving.lock`).
- `scripts/` & `tests/` — package allowlist gate (`scripts/check_public_package.py`), relation/contract verifiers, build scripts, and unit tests.
- Private research dossiers, client data, evaluation harnesses, and release controllers live outside this repository; stage allowlisted public files only.

## Repository Invariants & Validation (`python -B`)
1. Always pass `-B` (`PYTHONDONTWRITEBYTECODE=1`) to every Python invocation (including `-c`) so `__pycache__` is never created in this tree, and use the configured AOM serving Python 3.14 environment.
2. Never commit host-specific absolute paths, `.DS_Store`, secrets, or unapproved files; run checks from the repository root (`cd <repo_root>`):
   - `<serving-python> -B scripts/check_public_package.py`
   - `<serving-python> -B scripts/check_relations.py` and `<serving-python> -B scripts/check_engineering_contracts.py`
   - `<serving-python> -B -m unittest tests.<module>` (run non-socket test modules in sandbox; HTTP/loopback socket tests on host).
3. Never run deployment, `git push`, or release workflows without explicit owner authorization and `release-coordination`.
