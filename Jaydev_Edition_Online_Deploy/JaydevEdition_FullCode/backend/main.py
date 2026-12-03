from pathlib import Path
import shutil
import subprocess
import uuid

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

BASE = Path(__file__).resolve().parent
PROJECT = BASE.parent
UPLOADS = BASE / "uploads"
OUTPUTS = BASE / "outputs"
DIST = PROJECT / "frontend" / "dist"
MAX_UPLOAD_BYTES = 500 * 1024 * 1024  # 500 MB starter limit

UPLOADS.mkdir(parents=True, exist_ok=True)
OUTPUTS.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Jaydev Edition API")


def run(cmd: list[str]) -> str:
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-2500:] or "FFmpeg processing failed")
    return result.stdout


def duration_of(path: Path) -> float:
    out = run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ])
    return float(out.strip())


@app.get("/api/health")
def health():
    return {
        "ok": True,
        "app": "Jaydev Edition",
        "ffmpeg": shutil.which("ffmpeg") is not None,
        "ffprobe": shutil.which("ffprobe") is not None,
    }


@app.post("/api/process")
async def process_video(
    video: UploadFile = File(...),
    clip_count: int = Form(10),
    min_seconds: int = Form(15),
    max_seconds: int = Form(90),
    aspect: str = Form("9:16"),
):
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise HTTPException(500, "FFmpeg/FFprobe are not installed on the server.")
    if clip_count not in (10, 15, 20):
        raise HTTPException(400, "Clip count must be 10, 15, or 20.")
    if min_seconds < 5 or max_seconds < min_seconds or max_seconds > 180:
        raise HTTPException(400, "Invalid clip duration range.")
    if aspect not in ("9:16", "16:9", "1:1"):
        raise HTTPException(400, "Unsupported aspect ratio.")

    suffix = Path(video.filename or "video.mp4").suffix.lower() or ".mp4"
    if suffix not in (".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"):
        raise HTTPException(400, "Unsupported video file type.")

    job = uuid.uuid4().hex[:10]
    source = UPLOADS / f"{job}{suffix}"
    written = 0
    try:
        with source.open("wb") as f:
            while chunk := await video.read(1024 * 1024):
                written += len(chunk)
                if written > MAX_UPLOAD_BYTES:
                    raise HTTPException(413, "Maximum upload size is 500 MB on this starter build.")
                f.write(chunk)

        total = duration_of(source)
        if total < min_seconds:
            raise HTTPException(400, f"Video is shorter than the minimum clip length ({min_seconds}s).")

        clip_len = min(max_seconds, max(min_seconds, int(total / clip_count)))
        count = min(clip_count, max(1, int(total // clip_len)))
        if aspect == "9:16":
            vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
        elif aspect == "1:1":
            vf = "scale=1080:1080:force_original_aspect_ratio=increase,crop=1080:1080"
        else:
            vf = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080"

        clips = []
        for i in range(count):
            start = max(0.0, (total - clip_len) * i / max(1, count - 1))
            name = f"{job}_clip_{i + 1:02d}.mp4"
            dest = OUTPUTS / name
            run([
                "ffmpeg", "-y", "-ss", str(start), "-i", str(source),
                "-t", str(clip_len), "-vf", vf,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(dest)
            ])
            clips.append({
                "name": name,
                "url": f"/outputs/{name}",
                "start_seconds": round(start, 1),
                "duration_seconds": clip_len,
            })

        return {
            "job_id": job,
            "source_duration_seconds": round(total, 1),
            "clips": clips,
            "note": "This deployment build creates evenly spaced candidate clips. AI highlight ranking and the other advanced AI features are not yet implemented.",
        }
    except HTTPException:
        source.unlink(missing_ok=True)
        raise
    except Exception as exc:
        source.unlink(missing_ok=True)
        raise HTTPException(500, str(exc)) from exc
    finally:
        await video.close()


# Serve the built React website from the same host as the API.
if DIST.exists():
    assets = DIST / "assets"
    if assets.exists():
        app.mount("/assets", StaticFiles(directory=assets), name="assets")
    app.mount("/outputs", StaticFiles(directory=OUTPUTS), name="outputs")

    @app.get("/{full_path:path}")
    def serve_frontend(full_path: str):
        requested = (DIST / full_path).resolve()
        if full_path and requested.is_relative_to(DIST.resolve()) and requested.is_file():
            return FileResponse(requested)
        return FileResponse(DIST / "index.html")
else:
    app.mount("/outputs", StaticFiles(directory=OUTPUTS), name="outputs")
