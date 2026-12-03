from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import subprocess, uuid, shutil, json, math

ROOT = Path(__file__).parent
UPLOADS = ROOT / "uploads"
OUTPUTS = ROOT / "outputs"
UPLOADS.mkdir(exist_ok=True)
OUTPUTS.mkdir(exist_ok=True)

app = FastAPI(title="Jaydev Edition")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
app.mount("/outputs", StaticFiles(directory=OUTPUTS), name="outputs")

def ffmpeg_path():
    return shutil.which("ffmpeg")

@app.get("/", response_class=HTMLResponse)
def home():
    return (ROOT / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/api/status")
def status():
    return {
        "ffmpeg": bool(ffmpeg_path()),
        "message": "Local video processing is ready" if ffmpeg_path() else "FFmpeg not found. Install FFmpeg and reopen the app."
    }

@app.post("/api/process")
async def process_video(
    video: UploadFile = File(...),
    clip_count: int = Form(10),
    min_duration: int = Form(15),
    max_duration: int = Form(90),
    aspect: str = Form("9:16"),
    quality: str = Form("1080p")
):
    ffmpeg = ffmpeg_path()
    if not ffmpeg:
        return JSONResponse({"error": "FFmpeg is not installed or not on PATH."}, status_code=400)
    if clip_count not in (10, 15, 20):
        clip_count = 10
    min_duration = max(5, min(int(min_duration), 300))
    max_duration = max(min_duration, min(int(max_duration), 300))

    job = uuid.uuid4().hex[:10]
    suffix = Path(video.filename or "video.mp4").suffix or ".mp4"
    source = UPLOADS / f"{job}{suffix}"
    with source.open("wb") as f:
        while True:
            chunk = await video.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)

    probe = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(source)],
        capture_output=True, text=True
    )
    # Read duration via ffprobe when available.
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        source.unlink(missing_ok=True)
        return JSONResponse({"error": "ffprobe was not found. Reinstall FFmpeg with ffprobe included."}, status_code=400)
    meta = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(source)],
        capture_output=True, text=True
    )
    try:
        duration = float(meta.stdout.strip())
    except Exception:
        source.unlink(missing_ok=True)
        return JSONResponse({"error": "Could not read this video file."}, status_code=400)

    # MVP: evenly spaced candidate segments, not AI-ranked highlights.
    # Never downloads online videos; user supplies a local file they may use.
    span = min(max_duration, max(min_duration, int(duration / max(clip_count, 1))))
    if duration < min_duration:
        source.unlink(missing_ok=True)
        return JSONResponse({"error": f"Video is shorter than the minimum clip duration ({min_duration}s)."}, status_code=400)

    usable = max(0, duration - span)
    urls = []
    for i in range(clip_count):
        start = (usable * i / max(clip_count - 1, 1)) if clip_count > 1 else 0
        out = OUTPUTS / f"{job}_clip_{i+1:02d}.mp4"
        if aspect == "9:16":
            vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
        elif aspect == "1:1":
            vf = "scale=1080:1080:force_original_aspect_ratio=increase,crop=1080:1080"
        else:
            vf = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080"
        cmd = [
            ffmpeg, "-y", "-ss", str(start), "-i", str(source), "-t", str(span),
            "-vf", vf, "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "21", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", str(out)
        ]
        run = subprocess.run(cmd, capture_output=True, text=True)
        if run.returncode == 0 and out.exists():
            urls.append({"name": out.name, "url": f"/outputs/{out.name}", "seconds": span})
    source.unlink(missing_ok=True)
    if not urls:
        return JSONResponse({"error": "FFmpeg could not render clips. Check that the input has a supported video/audio codec."}, status_code=500)
    return {
        "job": job,
        "clips": urls,
        "note": "These are evenly spaced candidate clips. AI highlight ranking, captions, face swap, trend analysis and advanced effects are not connected in this starter build."
    }
