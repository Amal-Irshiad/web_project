# utils.py
import os
from datetime import datetime
from config import MEDIA_ROOT

def ensure_path(path):
    os.makedirs(path, exist_ok=True)
    return path

def media_path_for(page_id, kind="posts"):
    base = os.path.join(MEDIA_ROOT, str(page_id), kind)
    ensure_path(base)
    return base

def now_iso():
    return datetime.utcnow().isoformat() + "Z"
