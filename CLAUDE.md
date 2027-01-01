# CLAUDE.md

Guidance for AI assistants (and humans) working on this repository.

## What this is

HAarr is a Home Assistant custom integration (domain `haarr`, distributed through HACS)
for the *arr applications: Prowlarr, Sonarr and Radarr, built so that Lidarr and
Readarr can be added later. It is not affiliated with the Servarr projects.

## Hard rules

1. **Public repository: no personal context.** No real IP address, host name, person's
   name, real entity id, password or API key anywhere: code, tests, fixtures,
   screenshots, docs or release notes. Use neutral values (`192.0.2.10`, `example.com`,
   "Living room"). Recorded fixtures must be anonymised.
2. **No link to a Claude conversation.** Never write the claude[.]ai domain or a
   `Claude-Session` trailer line in commits, pull request titles or bodies, releases,
   docs or code. CI (`scripts/check_forbidden.py`) fails on them. Only exception: the
   generic product link (the domain followed by `/code` and nothing else), which the
   tool opening pull requests appends as a footer. A `Co-Authored-By` trailer is fine.
3. **Every pull request is a release.** Bump `version` in
   `custom_components/haarr/manifest.json` (SemVer, above the latest `v*` tag) and fill
   in both the `## English` and `## Français` sections of the pull request template.
   Those sections become the GitHub release notes and the `CHANGELOG.md` entry.
   Exception: Dependabot pull requests need neither, and merging one releases nothing.
4. **Code and identifiers in English; user-facing text in English and French.**
   `strings.json`, `translations/en.json` and `translations/fr.json` must have exactly
   the same keys. Documentation exists in both languages (`README.md` /
   `README.fr.md`, `docs/en/` / `docs/fr/`).
5. **Modern integration only**: config flow (no YAML), `DataUpdateCoordinator`, stable
   `unique_id`, `has_entity_name`, `translation_key` on every entity, diagnostics with
   redacted secrets, repairs for issues the user must fix. Target the Silver tier of the
   Integration Quality Scale.

## Layout

- `custom_components/haarr/`: the integration (manifest, translations, code).
- `frontend/`: the Lovelace card (TypeScript + Lit, built with esbuild, tested with
  vitest). `npm run build` writes `custom_components/haarr/frontend/haarr-card.js`,
  which is committed; CI fails if it is out of date.
- `tests/`: pytest with `pytest-homeassistant-custom-component`; `tests/scripts/` tests
  the CI scripts.
- `scripts/`: CI helpers (translations, version bump, release notes, forbidden strings,
  changelog).
- `.github/workflows/`: `ci.yml` (code), `pr-checks.yml` (pull request metadata),
  `release-on-merge.yml` (tag + release on merge), `release.yml` (reusable: builds
  `haarr.zip`, updates `CHANGELOG.md`).

## Commands

Python 3.14 is required (Home Assistant 2026.10+).

```bash
pip install -r requirements_test.txt -r requirements_lint.txt
ruff check . && ruff format --check .
pytest
python scripts/check_translations.py
python scripts/check_version.py
python scripts/check_forbidden.py repo
cd frontend && npm ci && npm run typecheck && npm test && npm run build
```

## Versions

- Minimum Home Assistant: `hacs.json` → `homeassistant`. Keep it in line with the
  version pinned by `pytest-homeassistant-custom-component` in `requirements_test.txt`.
- GitHub Actions: use the current major versions (Node.js 24 runtime).
