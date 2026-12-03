---
title: Jaydev Edition
emoji: 🎬
colorFrom: purple
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# Jaydev Edition

Private personal video workspace. This starter deployment accepts local video uploads and creates evenly spaced MP4 candidate clips using FFmpeg.

## Current implementation
- React/Vite frontend served by FastAPI from one origin.
- FastAPI upload endpoint and FFmpeg/FFprobe processing.
- 10, 15, or 20 candidate clips where the source duration permits.
- 9:16, 16:9, and 1:1 output framing.
- Configurable clip duration (5–180 seconds; recommended 15–90).
- 500 MB upload limit in this starter build.

## Not implemented yet
AI highlight ranking, YouTube URL ingestion, speech captions, character detection/tracking, face swap, trend analysis, generated hooks/titles/hashtags, and advanced automatic editing are not included in this build. The current clip selection is evenly spaced, not AI-selected.

## Local development
Backend (Python 3.12 recommended; FFmpeg must be installed):

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Frontend (in another terminal):

```bash
cd frontend
npm install
npm run dev
```

For local Vite development, either run the backend at port 8000 and set up a Vite proxy, or use the Docker deployment below for same-origin serving. The current frontend uses same-origin API paths.

## Hugging Face Spaces deployment
1. Create a **new Space** and choose **Docker** as the SDK.
2. Set Space visibility to **Private** in the Space settings, if your account/plan offers it. Do not put private videos in a public Space.
3. Push the entire contents of this repository (including `Dockerfile`, `README.md`, `frontend/`, and `backend/`) to the Space's Git repository.
4. Wait for the Docker build to finish, then open the Space URL.
5. Check `/api/health` on the Space URL. Both `ffmpeg` and `ffprobe` should report `true`.

## Important hosting limits and privacy
- The free CPU tier may be slow and may sleep when idle; it is not suitable for guaranteed fast processing of multi-hour videos.
- Container disk is not guaranteed persistent. Download generated clips promptly; files may disappear after restart/rebuild.
- This starter is not an authenticated multi-user application. Use a Private Space and verify that only your account can access it before uploading personal videos. Do not share the Space URL publicly.
- The 500 MB limit is an application-side limit, not a promise that the host can process every file under that size.
- Never commit passwords, API keys, or private tokens into the repository.
