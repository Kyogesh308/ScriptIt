from __future__ import annotations

# Fixed-point integer scale factors (TD-P1-03: no floats in persisted plans/bindings)
UM_PER_METRE = 1_000_000
UM_PER_MM = 1_000
UDEG_PER_DEG = 1_000_000
PPM_ONE = 1_000_000


def metres_to_um(val: float) -> int:
    return round(val * UM_PER_METRE)


def um_to_metres(um: int) -> float:
    return um / UM_PER_METRE


def deg_to_udeg(deg: float) -> int:
    return round(deg * UDEG_PER_DEG)


def udeg_to_deg(udeg: int) -> float:
    return udeg / UDEG_PER_DEG


def mm_to_um(mm: float) -> int:
    return round(mm * UM_PER_MM)


def quantise_vec3_um(xyz_metres: tuple[float, float, float]) -> tuple[int, int, int]:
    return (
        metres_to_um(xyz_metres[0]),
        metres_to_um(xyz_metres[1]),
        metres_to_um(xyz_metres[2]),
    )
