# vanaras/memory/memory_store.py

import os
import time
import logging
import fcntl
import errno
import json
import uuid
from datetime import datetime
from typing import List, Dict, Optional

import numpy as np
import faiss

from functools import wraps

from vanaras.config import MEMORY_INDEX_PATH, MEMORY_META_PATH, EMBED_DIM
from vanaras.llm.embedder import get_embedding

# ---------------------------------------------------------
# Logging
# ---------------------------------------------------------
_logger = logging.getLogger(__name__)

# Ensure index directory exists
_idx_dir = os.path.dirname(MEMORY_INDEX_PATH)
if _idx_dir:
    os.makedirs(_idx_dir, exist_ok=True)

LOCK_PATH = MEMORY_META_PATH + ".lock"
EMBED_SIZE = int(EMBED_DIM)


# ---------------------------------------------------------
# File Lock
# ---------------------------------------------------------
class FileLock:
    """Stable advisory lock on macOS & Linux using fcntl."""

    def __init__(self, path):
        self.path = path
        self.file = None

    def __enter__(self):
        dirpath = os.path.dirname(self.path)
        if dirpath:
            os.makedirs(dirpath, exist_ok=True)

        self.file = open(self.path, "a+")

        timeout = float(os.getenv("VANARAS_LOCK_TIMEOUT", "10"))
        start = time.time()
        attempts = 0

        while True:
            attempts += 1
            try:
                fcntl.flock(self.file, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return self
            except (BlockingIOError, OSError) as e:
                err = getattr(e, "errno", None)
                if err in (
                    errno.EACCES,
                    errno.EAGAIN,
                    getattr(errno, "EWOULDBLOCK", -1),
                ):
                    if (time.time() - start) >= timeout:
                        self.file.close()
                        raise RuntimeError(f"Lock timeout on {self.path}")
                    time.sleep(0.05)
                    continue
                self.file.close()
                raise

    def __exit__(self, exc_type, exc, tb):
        try:
            fcntl.flock(self.file, fcntl.LOCK_UN)
        finally:
            self.file.close()


# ---------------------------------------------------------
# Metadata helpers
# ---------------------------------------------------------
def _load_meta() -> Dict:
    if not os.path.exists(MEMORY_META_PATH):
        return {"next_faiss_id": 1, "items": []}

    try:
        with open(MEMORY_META_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        _logger.exception("Failed to read meta file")
        return {"next_faiss_id": 1, "items": []}


def _save_meta(meta: Dict):
    with open(MEMORY_META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------
# FAISS helpers
# ---------------------------------------------------------
def _create_index():
    base = faiss.IndexFlatIP(EMBED_SIZE)
    return faiss.IndexIDMap(base)


def _normalize_vec(vec: np.ndarray) -> np.ndarray:
    if vec.ndim == 1:
        tmp = vec.reshape(1, -1).astype("float32")
        faiss.normalize_L2(tmp)
        return tmp.reshape(-1)
    tmp = vec.astype("float32")
    faiss.normalize_L2(tmp)
    return tmp


def _rebuild_index_from_meta(meta: Dict) -> faiss.IndexIDMap:
    """
    NEVER call get_embedding() here.
    Only rebuild from already stored vectors.
    """
    idx = _create_index()
    items = meta.get("items", [])
    if not items:
        return idx

    vectors, ids = [], []
    for m in items:
        vec = m.get("_vector")
        if vec is None:
            # Skip items that don’t have stored vectors
            continue
        arr = np.array(vec, dtype="float32")
        arr = _normalize_vec(arr)
        vectors.append(arr)
        ids.append(int(m["faiss_id"]))

    if vectors:
        stacked = np.stack(vectors, axis=0).astype("float32")
        idx.add_with_ids(stacked, np.array(ids, dtype="int64"))

    return idx


# ---------------------------------------------------------
# Load index (NO EMBEDDING DURING IMPORT)
# ---------------------------------------------------------
_meta = _load_meta()
index = _rebuild_index_from_meta(_meta)

try:
    faiss.write_index(index, MEMORY_INDEX_PATH)
except Exception:
    pass


def _save_index(idx):
    try:
        faiss.write_index(idx, MEMORY_INDEX_PATH)
    except Exception:
        pass


# ---------------------------------------------------------
# Public API
# ---------------------------------------------------------


def add_memory(
    role: str, text: str, emb: Optional[List[float]] = None, category: str = "general"
) -> Dict:
    global index, _meta

    # ----------------------------------------------
    # 1) Generate embedding BEFORE acquiring lock
    # ----------------------------------------------
    if emb is None:
        _logger.debug("add_memory: generating embedding outside lock")
        emb = get_embedding(text)

    vec = np.array(emb, dtype="float32")
    vec = _normalize_vec(vec)

    # ----------------------------------------------
    # 2) Now lock and update index + meta
    # ----------------------------------------------
    with FileLock(LOCK_PATH):
        meta = _load_meta()
        faiss_id = int(meta.get("next_faiss_id", 1))
        uid = str(uuid.uuid4())

        item = {
            "uuid": uid,
            "faiss_id": faiss_id,
            "role": role,
            "text": text,
            "category": category,
            "timestamp": datetime.utcnow().isoformat(),
            "_vector": vec.tolist(),
        }

        meta.setdefault("items", []).append(item)
        meta["next_faiss_id"] = faiss_id + 1

        try:
            index.add_with_ids(
                np.array([vec], dtype="float32"),
                np.array([faiss_id], dtype="int64"),
            )
        except Exception:
            index = _rebuild_index_from_meta(meta)

        _save_index(index)
        _save_meta(meta)
        _meta = meta

    return {k: v for k, v in item.items() if k != "_vector"}


def list_memories() -> List[Dict]:
    with FileLock(LOCK_PATH):
        meta = _load_meta()
        return [
            {k: v for k, v in m.items() if k != "_vector"}
            for m in meta.get("items", [])
        ]


def get_memory(uuid_str: str) -> Optional[Dict]:
    with FileLock(LOCK_PATH):
        meta = _load_meta()
        for m in meta.get("items", []):
            if m["uuid"] == uuid_str:
                out = dict(m)
                out.pop("_vector", None)
                return out
    return None


def search_memories(query_emb: List[float], top_k: int = 5) -> List[Dict]:
    meta = _meta  # safe read without lock

    if not meta.get("items"):
        return []

    q = np.array(query_emb, dtype="float32")
    q = _normalize_vec(q)

    D, I = index.search(np.array([q], dtype="float32"), top_k)
    out = []

    for score, idx_id in zip(D[0], I[0]):
        if idx_id == -1:
            continue

        for m in meta["items"]:
            if int(m["faiss_id"]) == int(idx_id):
                out.append(
                    {
                        "uuid": m["uuid"],
                        "text": m["text"],
                        "role": m["role"],
                        "category": m["category"],
                        "timestamp": m["timestamp"],
                        "score": float(score),
                    }
                )
                break

    return out


def delete_memory_by_uuid(uuid_str: str) -> bool:
    global index, _meta

    with FileLock(LOCK_PATH):
        meta = _load_meta()
        items = meta.get("items", [])

        target = None
        for m in items:
            if m["uuid"] == uuid_str:
                target = m
                break

        if not target:
            return False

        faiss_id = int(target["faiss_id"])
        meta["items"] = [m for m in items if m["uuid"] != uuid_str]

        try:
            index.remove_ids(np.array([faiss_id], dtype="int64"))
        except Exception:
            index = _rebuild_index_from_meta(meta)

        _save_index(index)
        _save_meta(meta)
        _meta = meta

    return True
