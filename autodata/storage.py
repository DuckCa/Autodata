import os
import json
from datetime import datetime

CHECKPOINT_DIR = "checkpoints"
OUTPUT_DIR = "output"

def _ensure_dirs():
    os.makedirs(CHECKPOINT_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

def save_checkpoint(doc_id: str, round_num: int, state: dict):
    _ensure_dirs()
    file_path = os.path.join(CHECKPOINT_DIR, f"{doc_id}_checkpoint.json")
    
    data = {
        "round": round_num,
        "state": state,
        "timestamp": datetime.now().isoformat()
    }
    
    # Write atomically
    temp_path = f"{file_path}.tmp"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(temp_path, file_path)

def load_checkpoint(doc_id: str) -> tuple:
    file_path = os.path.join(CHECKPOINT_DIR, f"{doc_id}_checkpoint.json")
    if not os.path.exists(file_path):
        return 1, {}
        
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("round", 1), data.get("state", {})
    except Exception:
        return 1, {}

def clear_checkpoint(doc_id: str):
    file_path = os.path.join(CHECKPOINT_DIR, f"{doc_id}_checkpoint.json")
    if os.path.exists(file_path):
        os.remove(file_path)

def append_to_jsonl(entry: dict):
    _ensure_dirs()
    file_path = os.path.join(OUTPUT_DIR, "autodata_finetune_dataset.jsonl")
    
    with open(file_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def read_markdown_file(file_path: str) -> str:
    # Try UTF-8 first, fall back to auto-detection
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except UnicodeDecodeError:
        # Auto-detect encoding for files saved with non-UTF-8 editors
        with open(file_path, "rb") as f:
            raw = f.read()
        # Try common encodings before giving up
        for enc in ["utf-8-sig", "windows-1252", "latin-1", "cp1258"]:
            try:
                return raw.decode(enc)
            except (UnicodeDecodeError, LookupError):
                continue
        # Last resort: ignore bad bytes
        return raw.decode("utf-8", errors="ignore")
