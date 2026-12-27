"""Character presets (v4.1): ready cast members, pick and pose.
Each returns a puppet.Character with a locked identity.
"""
try:
    from puppet import Character
except ImportError:
    from .puppet import Character

PRESETS = {
    "folk_boy": dict(skin=(244, 194, 155), hair=(40, 30, 25),
                     shirt=(245, 197, 66), pants=(240, 235, 220),
                     hair_style="short"),
    "folk_girl": dict(skin=(250, 205, 170), hair=(25, 18, 15),
                      shirt=(240, 120, 160), pants=(200, 60, 90),
                      hair_style="long"),
    "city_boy": dict(skin=(238, 185, 145), hair=(20, 20, 22),
                     shirt=(70, 130, 220), pants=(45, 50, 70),
                     hair_style="short"),
    "city_girl": dict(skin=(252, 210, 180), hair=(90, 55, 30),
                      shirt=(120, 200, 190), pants=(250, 245, 240),
                      hair_style="long"),
    "elder": dict(skin=(230, 180, 140), hair=(220, 220, 220),
                  shirt=(235, 230, 215), pants=(160, 150, 135),
                  hair_style="short", head_ratio=0.20),
    "child": dict(skin=(250, 205, 170), hair=(35, 25, 20),
                  shirt=(255, 140, 90), pants=(90, 180, 120),
                  hair_style="short", head_ratio=0.30),
}


def get_preset(name):
    if name not in PRESETS:
        raise ValueError(f"unknown preset {name}; choose {sorted(PRESETS)}")
    return Character(**PRESETS[name])
