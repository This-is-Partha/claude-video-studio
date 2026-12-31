# Recipe 04 — Rooftop chase (scene engine)

A 12-second chase across golden-hour rooftops, vertical + landscape
from one list. Copy, rename characters, adjust captions to the song.

```json
{"characters": {"boy": {"preset": "city_boy"},
                "cat": {"preset": "child", "shirt": [60,60,70]}},
 "scenes": [
  {"scene": "rooftop", "dur": 4, "caption": "He ran across the roofs",
   "camera": {"pan": [-0.06, 0.06]},
   "cast": [{"who": "boy", "from": 0.1, "to": 0.72, "action": "run",
             "expr": "surprised"}]},
  {"scene": "rooftop", "dur": 4, "caption": "The cat was faster",
   "camera": {"pan": [0.05, -0.05], "zoom": [1.0, 1.12]},
   "cast": [{"who": "cat", "from": 0.85, "to": 0.3, "action": "run",
             "height": 0.34, "expr": "laugh"},
            {"who": "boy", "from": 0.62, "to": 0.45, "action": "run",
             "expr": "surprised"}]},
  {"scene": "balcony", "dur": 4, "caption": "Safe at last",
   "particles": "fireflies", "camera": {"zoom": [1.12, 1.0]},
   "cast": [{"who": "boy", "x": 0.42, "action": "wave", "expr": "laugh"},
            {"who": "cat", "x": 0.62, "action": "idle", "height": 0.34,
             "expr": "smile"}]}]}
```

Run:
```
python code/scene_engine.py chase.json --test-frame chase.png   # look first
python code/scene_engine.py chase.json --format both --fps 60 \
    --audio song.mp3 --out-prefix chase
```
Deliver only with the printed QA report. Clothes lines, water tank and
city layers parallax automatically; one wind moves cloth and hair.
