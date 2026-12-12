# Implementation status — v0.1.0

Implemented in source: local dashboard, series/seasons/episode create/edit, production status, character records/references, media upload/preview, draft AI jobs, local publishing/export, manual cost ledger, settings/connection information, responsive burgundy design.

Validation performed in authoring environment:
- Python API integration tests: 6 passed (SQLite persistence, validation, character/media associations, approval/publish, costs/jobs, browser-origin guard).
- Frontend pure JavaScript domain tests: 3 passed.
- TypeScript/TSX syntax transpilation: 0 diagnostics.
- Shell syntax and ZIP integrity checked.

Not verified: frontend full dependency installation, type checking/build, browser rendering and macOS end-to-end startup. The authoring environment had no npm registry DNS access (`EAI_AGAIN`). `setup.sh` performs full dependency installation, build and tests on the target machine. No npm lockfile was fabricated; npm generates it during installation.

Deferred: real AI, GPU, background workers, authentication, user accounts, deletion/version history, actual mobile publishing, public DNS/hosting, live provider cost tracking, automated video QA, production database migrations. Local media validation is extension/size based, not codec or malware verification. The branding SVG is a provisional approximation of the chosen D/play mark, not a traced original.

## Manual browser smoke test

- Open the dashboard and verify all counts initially zero.
- Create a series, season, episode, edit script and storyboard.
- Create a character and attach a real local PNG/JPEG reference.
- Attach a playable MP4, open Media Library, test playback.
- Plan a job, verify it remains a draft.
- Review and approve episode, then publish locally and download JSON.
- Add 12.50 EUR cost; verify dashboard. Restart services and verify persistence.
- Check keyboard navigation, collapsed sidebar and reduced motion.
