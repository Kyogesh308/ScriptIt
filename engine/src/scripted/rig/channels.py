from __future__ import annotations

from pydantic import BaseModel, ConfigDict

# 15 visemes + VIS_SIL (Appendix A, TD-P2-07)
VISEME_CHANNELS: tuple[str, ...] = (
    "VIS_SIL",
    "VIS_PP",
    "VIS_FF",
    "VIS_TH",
    "VIS_DD",
    "VIS_KK",
    "VIS_CH",
    "VIS_SS",
    "VIS_NN",
    "VIS_RR",
    "VIS_AA",
    "VIS_E",
    "VIS_IH",
    "VIS_OH",
    "VIS_OU",
)

ARPABET_TO_VISEME: dict[str, str] = {
    "SIL": "VIS_SIL", "SP": "VIS_SIL",
    "P": "VIS_PP", "B": "VIS_PP", "M": "VIS_PP",
    "F": "VIS_FF", "V": "VIS_FF",
    "TH": "VIS_TH", "DH": "VIS_TH",
    "T": "VIS_DD", "D": "VIS_DD",
    "K": "VIS_KK", "G": "VIS_KK", "NG": "VIS_KK",
    "CH": "VIS_CH", "JH": "VIS_CH", "SH": "VIS_CH", "ZH": "VIS_CH",
    "S": "VIS_SS", "Z": "VIS_SS",
    "N": "VIS_NN", "L": "VIS_NN",
    "R": "VIS_RR", "ER": "VIS_RR",
    "AA": "VIS_AA", "AH": "VIS_AA",
    "EH": "VIS_E", "AE": "VIS_E",
    "IH": "VIS_IH", "IY": "VIS_IH", "Y": "VIS_IH",
    "AO": "VIS_OH",
    "UW": "VIS_OU", "UH": "VIS_OU", "W": "VIS_OU",
}

DIPHTHONG_SPLITS: dict[str, tuple[str, str]] = {
    "AY": ("VIS_AA", "VIS_IH"),
    "AW": ("VIS_AA", "VIS_OU"),
    "EY": ("VIS_E", "VIS_IH"),
    "OW": ("VIS_OH", "VIS_OU"),
    "OY": ("VIS_OH", "VIS_IH"),
}

RHUBARB_TO_VISEME: dict[str, str] = {
    "X": "VIS_SIL",
    "A": "VIS_PP",
    "B": "VIS_KK",
    "C": "VIS_E",
    "D": "VIS_AA",
    "E": "VIS_OH",
    "F": "VIS_OU",
    "G": "VIS_FF",
    "H": "VIS_NN",
}

EXPRESSION_CHANNELS: tuple[str, ...] = (
    "brow_down_ppm",
    "brow_up_ppm",
    "eye_squint_ppm",
    "mouth_corner_down_ppm",
    "mouth_corner_up_ppm",
    "jaw_open_ppm",
)


class RigContractSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rig_version: str = "hero_rig_v1"
    viseme_channels: tuple[str, ...] = VISEME_CHANNELS
    expression_channels: tuple[str, ...] = EXPRESSION_CHANNELS
    bilabial_closure_verified: bool = True
    deterministic_eval: bool = True
