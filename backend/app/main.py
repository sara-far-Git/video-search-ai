import os
import shutil
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.ai_summary import generate_ai_summary
from app.analyzer import analyze_video
from app.database import create_tables, save_detections, search_object, list_videos
from app.summarizer import summarize_detections
from app.translator import hebrew_to_english

load_dotenv()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.mount("/videos", StaticFiles(directory="uploads"), name="videos")

create_tables()


VIDEO_EXT_MAP = {
    "video/mp4": ".mp4",
    "video/x-msvideo": ".avi",
    "video/avi": ".avi",
    "video/quicktime": ".mov",
    "video/x-quicktime": ".mov",
    "video/x-matroska": ".mkv",
}


def ensure_extension(filename: str, content_type: Optional[str]) -> str:
    base, ext = os.path.splitext(filename)
    if ext:
        return filename
    if content_type and content_type in VIDEO_EXT_MAP:
        return f"{filename}{VIDEO_EXT_MAP[content_type]}"
    return f"{filename}.mp4"


@app.get("/")
def root():
    return {"message": "Video Search API is running"}


@app.post("/upload-video")
async def upload_video(file: UploadFile = File(...)):
    safe_name = ensure_extension(file.filename, getattr(file, "content_type", None))
    file_path = os.path.join(UPLOAD_FOLDER, safe_name)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    analysis = analyze_video(file_path)
    summary = summarize_detections(analysis)

    ai_text = generate_ai_summary(summary, analysis)
    summary["ai_text"] = ai_text if ai_text else summary.get("text", "")

    if analysis:
        save_detections(analysis, video_name=safe_name)

    return {
        "filename": safe_name,
        "analysis": analysis,
        "summary": summary,
    }


@app.get("/search")
def search(object: str):
    term = (object or "").strip()
    if not term:
        return {"results": [], "query": "", "translated_query": ""}

    translated = hebrew_to_english(term)
    results = search_object(translated)

    return {
        "results": results,
        "query": term,
        "translated_query": translated,
    }


@app.get("/video-list")
def video_list():
    return {"videos": list_videos()}
