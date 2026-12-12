# DramaRO Studio

Private local workspace for producing AI-generated vertical micro-dramas. Separate from the DramaRO mobile app.

## Start on macOS

Requirements: Node.js 22+ (LTS recommended), Python 3.11+, npm, internet access for dependency installation. No API keys, paid services or GPU required.

Open this extracted folder in VS Code (File → Open Folder). In its integrated terminal:

```bash
bash setup.sh
bash start.sh
```

Open **http://127.0.0.1:5173** in your browser. The backend runs at **http://127.0.0.1:8000/docs**. Keep the terminal open; Ctrl+C stops the development services. `setup.sh` installs dependencies, builds the frontend and runs tests. `start.sh` is all you need on subsequent sessions.

If setup fails, read the first error rather than repeating installation. The setup script does not use sudo. On a company-managed Mac, use only authorized personal-development resources.

## First production

1. Seriale → Serial nou → create a season → create an episode.
2. Add its script and storyboard; create characters and upload reference images.
3. AI Factory → plan a job (no generation is performed yet).
4. Upload a final video to an editable episode, move it to Quality review, then Aprobat.
5. Publicare → Publică local → export the catalog JSON. This does **not** publish to the mobile app or internet.
6. Record expenses manually in Costuri.

## Storage and backup

`data/studio.sqlite3` stores project metadata; `data/media/` stores uploaded files. Stop the services before backing up the complete `data/` directory. These files are excluded from Git. No initial demo records or fabricated metrics are included.

Optional: export `DRAMARO_DATA_DIR=/absolute/path/to/your/data` before running the start script (use a private directory). `.env.example` is documentation only, not loaded automatically.

## Troubleshooting

- Missing Python / wrong version: install Python 3.11+ from python.org or your approved package manager.
- Port 8000 / 5173 occupied: find the existing process with `lsof -nP -iTCP:8000 -sTCP:LISTEN` (or `5173`). Stop only your own previous Studio session. Both ports are fixed by default.
- Frontend cannot connect: confirm the backend at `http://127.0.0.1:8000/api/health`.
- Installation on restricted networks: use an authorized network/package mirror. Do not disable corporate security.
- For independent terminals, backend: `cd backend && .venv/bin/python -m uvicorn studio.main:app --host 127.0.0.1 --port 8000`; frontend: `cd frontend && npm run dev` from the project root.

## Status

Local MVP. No authentication, cloud deployment, GPU provisioning, real AI inference, payments or mobile integration. Do not expose this version on a public hostname or via tunnel. See `ARCHITECTURE.md` and `docs/IMPLEMENTATION_STATUS.md`.
