import sqlite3

DB_NAME = "video.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            object TEXT,
            time REAL,
            video_name TEXT
        )
    """)

    # Migration: add video_name column if it doesn't exist yet
    existing = {row[1] for row in cursor.execute("PRAGMA table_info(detections)")}
    if "video_name" not in existing:
        cursor.execute("ALTER TABLE detections ADD COLUMN video_name TEXT")

    conn.commit()
    conn.close()


def save_detections(detections, video_name: str = ""):
    conn = get_connection()
    cursor = conn.cursor()

    for d in detections:
        cursor.execute(
            "INSERT INTO detections (object, time, video_name) VALUES (?, ?, ?)",
            (d["object"], d["time"], video_name),
        )

    conn.commit()
    conn.close()


def search_object(object_name: str):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT object, time, video_name FROM detections WHERE object = ?",
        (object_name,),
    )

    results = cursor.fetchall()
    conn.close()

    return [
        {"object": row[0], "time": row[1], "video_name": row[2] or ""}
        for row in results
    ]


def list_videos():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT video_name, COUNT(*) as detection_count, MIN(time) as first_time
        FROM detections
        WHERE video_name IS NOT NULL AND video_name != ''
        GROUP BY video_name
        ORDER BY rowid DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return [
        {"video_name": row[0], "detection_count": row[1], "first_time": row[2]}
        for row in rows
    ]
