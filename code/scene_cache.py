"""Incremental scene cache (v4.4): re-render only what changed.

Each scene is keyed by a hash of its inputs (code/text/params). When the
owner asks for a small change — one line, one color — only the changed
scene re-renders; unchanged scenes reuse their previous render. Saves
time and tokens in Claude chat.
"""
from __future__ import annotations

import hashlib
import json
import os


def scene_key(scene_id: str, inputs) -> str:
    """Stable hash of a scene's inputs (dict/list/str)."""
    blob = json.dumps({"id": scene_id, "inputs": inputs},
                      sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


class SceneCache:
    """Maps scene_id -> {key, path} in a JSON manifest beside the renders."""

    def __init__(self, cache_dir: str):
        self.dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        self.manifest_path = os.path.join(cache_dir, "scene_cache.json")
        self.manifest = {}
        if os.path.exists(self.manifest_path):
            try:
                self.manifest = json.load(open(self.manifest_path, encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                self.manifest = {}

    def _save(self):
        json.dump(self.manifest, open(self.manifest_path, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)

    def lookup(self, scene_id: str, inputs) -> str | None:
        """Return the cached render path if inputs are unchanged, else None."""
        entry = self.manifest.get(scene_id)
        if entry and entry.get("key") == scene_key(scene_id, inputs):
            path = entry.get("path")
            if path and os.path.exists(path):
                return path
        return None

    def store(self, scene_id: str, inputs, render_path: str) -> str:
        self.manifest[scene_id] = {"key": scene_key(scene_id, inputs),
                                   "path": render_path}
        self._save()
        return render_path

    def plan(self, scenes: list[dict]) -> dict:
        """scenes: [{id, inputs}]. Returns {render: [ids], reuse: {id: path}}."""
        render, reuse = [], {}
        for s in scenes:
            hit = self.lookup(s["id"], s["inputs"])
            if hit:
                reuse[s["id"]] = hit
            else:
                render.append(s["id"])
        return {"render": render, "reuse": reuse}
