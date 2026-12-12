# Architecture

React 19 + TypeScript + Vite frontend; FastAPI / Pydantic backend; SQLite with foreign keys; local filesystem media storage. Both development services bind to loopback. Vite proxies `/api` to FastAPI to keep browser requests same-origin. FastAPI serves interactive OpenAPI docs at `/docs`.

## Domain

Series → seasons → episodes; series → characters. Media can refer to a series, episode or character; uploaded filenames are sanitized and mapped to random server filenames. Costs are recorded in integer EUR cents. Job drafts contain engine and prompt, but are never executed. Dashboard counts and costs derive from SQLite, not mock data.

Episode states: draft, script, storyboard, video, audio, editing, review, approved, published. Approval requires review status and an attached final video. Approved/published episode data is locked until approval/publication is withdrawn. Publishing is local metadata only; JSON export includes local media IDs, not public URLs. Quality review is manual; the backend does not verify video quality or decode uploaded media.

## Files

- `frontend/src/main.tsx`: application shell, navigation, shared fetch/error state.
- `frontend/src/pages.tsx`: workspace modules, form actions, previews.
- `frontend/src/ui.tsx`: icons, accessible native dialog and components.
- `frontend/src/api.ts`, `types.ts`, `domain.mjs`: API client, types and utility functions.
- `frontend/src/styles.css`: burgundy/graphite/off-white tokens, selective frosted surfaces, responsive layout.
- `backend/studio/db.py`, `models.py`, `main.py`: persistence, request validation, REST API.
- `backend/studio/integrations.py`: future adapter protocols (generation, GPU, publishing).

## Future boundaries

1. Add ComfyUI adapter, then benchmark a real image-to-video workflow with capped GPU spending.
2. Add TTS and FFmpeg adapters, generation results, queue, retries and audit log.
3. Add authentication, authorization, migrations, backup and deployment controls; migrate to PostgreSQL/object storage when justified.
4. Implement a separate consumer API and authenticated video delivery; integrate with the mobile app only after a stable catalog contract.

This MVP is not designed for multi-user or internet-facing deployment. Origin checks are not authentication. Upload checks cover filename, type by extension, associations, size and safe storage paths; they do not scan malware or verify actual encoded formats. Do not upload untrusted material. Before public deployment, enforce request size limits at the gateway, inspect media content, introduce authorization, rate limits, secure sessions and operational monitoring.
