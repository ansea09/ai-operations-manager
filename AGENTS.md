# Repository `ai-operations-manager-public`: Public AOM Corpus & MCP Server (`X3`, `public-oss`)

Public open-source repository (`public-oss`) hosting the read-only AI Operations Manager (AOM) English method corpus (`corpus/`), HTML reader and MCP server (`aom/`), operation contracts and schemas (`contracts/`, `schemas/`), and client skill (`skills/operations-manager/`). Global runtime rules (`X2`) and FPF admission (`T0–T3`) retain priority and are not duplicated here.

## Scope & Key Entry Points
- `corpus/` & `selections/` — published guides (`OM.G01–G18`), patterns, causal models, trade-offs, cases, and bibliography (`package-manifest.json`).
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

## Web Design System Contract (`aom/assets/library.css`, `aom/web*.py`)
1. **Model Invariants (Single-Tier Semantic `:root` Tokens & Role Grammar)**:
   - **Token-Only Font Sizes & Colors**: Outside `:root`, `@media (prefers-color-scheme: dark) { :root { ... } }`, and `@media print`, `aom/assets/library.css` contains zero raw font-size literals (`px`, `rem`, `pt`, `vw`, `vh`, `cqi`, `cqw`, `%`, `clamp()`, `min()`, `max()`), zero raw color literals (`#hex`, `rgb/rgba`, `hsl/hsla`, `hwb`, `lab/lch`, `oklab/oklch`, CSS named colors, `light-dark()`), and zero hardcoded `font-family` names. The 45 visual custom properties in light `:root` have the same names in dark `:root`, and `aom/web*.py` emits zero inline `style="..."` attributes or `<style>` elements.
   - **Strict Three-Font Roles & Semantic Scale Bindings**:
     - `var(--serif)` (`Source Serif 4`) — `h1`–`h4`, `.wordmark`, `.publisher-name`, and decorative `.card-title` only.
     - `var(--sans)` (`Atkinson Hyperlegible Next`) — all human prose, UI controls, nav, tabs, `<legend>`, tables, `.read-time`, eyebrows (`.kicker`, `.at-a-glance-title`, `.privacy-note-title`, `.agent-spec-banner-title`), `.deliverable-badge`, and `.edition`. Long-form prose containers (`.reader-main`, `.reading-body`, `.info-page`, `.privacy-page`) bind `var(--text-reading)`; general copy and card descriptions bind `var(--text-body)`; navigation, chrome, and `.publisher` footer links (beneath `var(--text-h2)` `.publisher-name`) bind `var(--text-ui)`; compact inputs, tabs, and filter controls bind `var(--text-label)`, an alias for `--text-ui`. The seven primary sizes keep at least 13.5% between adjacent steps at 320–1920 CSS px with a 16px root.
     - `var(--mono)` (`IBM Plex Mono`) — machine IDs (`.id`, `.local-nav li code`, `.card-id`, `.scenario-card-meta`), compact taxonomic chips (`.genre-badge`), `/mcp` endpoints, hashes, and `code`/`pre` only; multi-word English prose never uses `var(--mono)`.
   - **Injective Affordance Cues, Spacing Scope & Guardrails**: Interactive controls (`.button`, `.tab-label`, `.nav-cta`, `.header-search-btn`) carry `>= 2.75rem` (`44px`) hit heights plus `:hover` and `:focus-visible` states; non-interactive taxonomic `.genre-badge` uses flat `var(--mono)` tint; expected work-product `.deliverable-badge` uses `var(--sans)` with a `3px` inline-start border. Top-level section rhythm uses `var(--space-section)` (`main > :first-child` at `margin-top: 0`, reading columns bounded to `68–70ch`), while component-local micro-paddings and radii remain bounded local `rem`/`em`/`px` (admitted omission). Non-compensable guardrails: `WCAG AAA >= 7.0:1` text contrast across `--paper`, `--sheet`, and `--wash` (and `>= 3.0:1` on `--border-strong` / `--deliverable-border`) in both Light and Dark themes, single-row desktop header above `78rem` with the complete search placeholder visible (`white-space: nowrap` on `.wordmark`), `forced-colors` outlines, Zero-JS CSS tabs, and `100% English-only` web UI copy.
2. **Agent Obligations & CI Gate (`tests/test_web_onboarding.py`)**:
   - Before styling or editing any web component, authors and coding agents MUST reuse or declare semantic tokens in both Light and Dark `:root`, MUST NOT introduce inline styles in `aom/web*.py` or raw colors/font-sizes in `library.css`, and MUST run `tests.test_web_onboarding` (`test_design_system_token_guard_blocks_raw_font_sizes_and_colors`), which fails CI on any token, parity, inline-style, `WCAG AAA >= 7.0:1` contrast, or `< 44px` target violation.
