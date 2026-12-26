"""Checkpoint progress so a resumed Claude session continues, not restarts.

save({"scenes_done": [...], "settings": {...}, "next": "scene 4"})
state = load()  # None if no checkpoint
"""
import json
import os

DEFAULT = "checkpoint.json"


def save(state, path=DEFAULT):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)  # atomic: a crash never corrupts the checkpoint
    return path


def load(path=DEFAULT):
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None  # corrupt checkpoint: start fresh, do not crash


def mark_scene_done(scene, path=DEFAULT):
    state = load(path) or {"scenes_done": []}
    if scene not in state["scenes_done"]:
        state["scenes_done"].append(scene)
    save(state, path)
    return state
