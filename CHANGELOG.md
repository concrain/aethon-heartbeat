# Changelog

All notable changes to aethon-heartbeat are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.3] - 2026-05-10

### Changed
- [DEV-231] Pin python = 3.13.* in pixi.toml (enforce SS27)
- [DEV-273] Delete .gitlab-ci.yml -- orchestrator owns pipeline (ADR-045)
- [DEV-383] Remove version from pixi.toml -- pyproject.toml is library SSOT

## [1.0.2] - 2026-04-16

### Changed
- [DEV-116] Pin all pixi dev dependencies to exact versions
- [BIZ-000] Regenerate pixi.lock to match == constraints

### Fixed
- [BIZ-000] Add workflow:rules to suppress duplicate CI pipelines

## [1.0.1] - 2026-04-10

### Changed
- [DEV-103] Migrate to pyright + shared lint template (ADR-037)

### Fixed
- [DEV-103] Remove unused imports flagged by ruff
- [DEV-129] Lower requires-python to >=3.12 for shell runner compatibility

## [1.0.0] - 2026-03-15

### Added
- [ARCH-022] Initial release: `HeartbeatLoop` ABC and `HeartbeatResult` dataclass
- Zero-dependency periodic state reconciler pattern (ADR-033)
- Async `run_once()` and `run()` loop with configurable interval
- Sync `run_once_sync()` entry point for non-async callers
- Error isolation: `on_error()` hook, errors counted but never block remaining items
