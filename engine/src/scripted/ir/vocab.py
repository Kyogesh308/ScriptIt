CAMERA_SIZES = frozenset({
    "establishing",
    "wide",
    "medium",
    "close_up",
    "extreme_close_up",
    "over_the_shoulder",
})

CAMERA_ANGLES = frozenset({
    "eye_level",
    "high",
    "low",
    "top_down",
    "other",
})

CAMERA_MOVEMENTS = frozenset({
    "static",
    "pan",
    "tilt",
    "dolly",
    "tracking",
    "crane",
    "orbit",
    "handheld",
    "zoom",
    "other",
})

TRANSITIONS_OUT = frozenset({
    "cut",
    "dissolve",
    "fade_in",
    "fade_out",
    "wipe",
    "push",
    "slide",
    "zoom",
    "match_cut",
    "other",
})

SPATIAL_RELATIONS = frozenset({
    "behind",
    "in_front_of",
    "left_of",
    "right_of",
    "between",
    "facing",
    "near",
    "on",
    "attached_to",
})
