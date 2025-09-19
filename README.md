Fingrow Pro V2.0 — Ready-to-deploy stock prediction app (Render + Vercel)

This package contains a complete scaffold for Fingrow Pro V2.0:
- Backend: FastAPI (backend/app) with predictor, utils, retrainer, entrypoint, Dockerfile
- Trainer: backend/train/train_with_fmp_full.py (full trainer to fetch FMP data and train models)
- Frontend: React (Vite) + simple UI + PWA support (frontend/)
- Docker-compose, .env.example, and instructions

IMPORTANT: This ZIP does NOT perform training here. You must provide your FMP API key via Render environment variables.


Update V2.1: Added backend/train placeholder trainer to avoid Docker COPY errors.
