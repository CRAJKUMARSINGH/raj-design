"""Versioned inputs for the legacy design replay."""

from dataclasses import asdict, dataclass, fields
import math
from sys import float_info
from types import NoneType
from typing import get_args
from design import geometry, quantities


BINDINGS = {
    "hfl": "HYDRAULICS!F4",
    "manning_n": "HYDRAULICS!C32",
    "silt_factor": "afflux calculation!G27",
    "sbc_t_m2": "STABILITY CHECK FOR PIER!E17",
    "rock_embedment": "STABILITY CHECK FOR PIER!E19",
}
CASE_LABELS = {
    "som": "SOM submersible",
    "sirval": "SIRVAL high-level",
    "bedach-high": "BEDACH high-level skew",
    "bedach-submersible": "BEDACH submersible skew",
}


@dataclass(frozen=True)
class LegacyProject:
    schema_version: int = 1
    case: str = "som"
    hfl: float | None = None  # metres, reduced level
    manning_n: float | None = None  # legacy Manning roughness coefficient
    silt_factor: float | None = None  # legacy scour equation silt factor
    sbc_t_m2: float | None = None  # workbook convention: t/m²
    rock_embedment: float | None = None  # metres

    @classmethod
    def parse(cls, payload):
        if isinstance(payload, cls):
            return payload
        if not isinstance(payload, dict):
            raise ValueError("A project must be a JSON object.")
        unknown = payload.keys() - {field.name for field in fields(cls)}
        if unknown:
            raise ValueError("Unknown project fields: " + ", ".join(sorted(unknown)))
        return cls(**payload)

    def __post_init__(self):
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise ValueError("Unsupported project schema version.")
        if not isinstance(self.case, str) or self.case not in CASE_LABELS:
            raise ValueError("Select a supported legacy workbook case.")
        if self.case != "som" and self.overrides:
            raise ValueError("This replay uses source inputs. Overrides are available for SOM.")
        for field in BINDINGS:
            value = getattr(self, field)
            if value is None:
                continue
            if type(value) not in (float, int) or not math.isfinite(value):
                raise ValueError(f"{field} requires a finite number.")
            if field in {"manning_n", "silt_factor", "sbc_t_m2"} and value <= 0:
                raise ValueError(f"{field} must be positive.")
            if field == "rock_embedment" and value < 0:
                raise ValueError("Rock embedment must be zero or greater.")

    @property
    def overrides(self):
        return {cell: getattr(self, name) for name, cell in BINDINGS.items()
                if getattr(self, name) is not None}

    def to_dict(self):
        return {name: value for name, value in asdict(self).items() if value is not None}


@dataclass(frozen=True)
class GeometryProject:
    """Preliminary bridge geometry in metres and degrees."""

    n: int = 8
    span: float = 10.8
    width: float = 8.4
    pier: float = 1.2
    skew: float = 0
    hfl: float = 87.75
    deck: float = 89.78
    thickness: float = .75
    rate: float = 0

    def __post_init__(self):
        for field in fields(self):
            value = getattr(self, field.name)
            if type(value) not in (float, int) or not math.isfinite(value):
                raise ValueError(f"{field.name} requires a finite number.")
        self.results()

    def results(self):
        g = geometry(self.n, self.span, self.width, self.pier, self.skew, self.hfl, self.deck)
        return {**g, **quantities(g, self.thickness, self.rate)}


INTAKE_TRIAL_FIELDS = ("n", "span", "pier", "thickness", "deck")


def geometry_from_intake(intake, trial):
    """Use registered levels and deck width with explicit trial dimensions."""
    source = intake["project"]
    if source["alignment"] is None:
        raise ValueError("Confirm alignment in the intake workbook before generating a schematic.")
    if source["alignment"] == "Skew" and source["skew_deg"] is None:
        raise ValueError("Enter the skew angle in the intake workbook before generating a schematic.")
    if trial["deck"] <= source["hfl_m"] and source["bridge_type"] == "High-level":
        raise ValueError("For a high-level schematic, use a trial deck level above the intake HFL.")
    return GeometryProject(**trial, width=source["deck_width_m"], hfl=source["hfl_m"],
                           skew=source["skew_deg"] if source["alignment"] == "Skew" else 0)


# ---------------------------------------------------------------------------
# Bridge-wide project model (Item 22)
# ---------------------------------------------------------------------------

import json as _json
import sqlite3 as _sqlite3
from pathlib import Path as _Path


@dataclass(frozen=False)
class BridgeProject:
    """
    Bridge-wide project model covering survey, geometry, foundation, materials and loads.

    All fields are optional; defaults come from SOM workbook values where available.
    Call validate() after construction to check the input data.
    Not certified for construction use.
    """

    schema_version: int = 1

    # Survey
    site_name: str = ""
    road_name: str = ""
    chainage_km: float | None = None
    state: str = ""
    hfl_m: float | None = None             # metres RL
    bed_level_m: float | None = None       # metres RL
    discharge_m3s: float | None = None     # m³/s
    roughness_n: float | None = None       # Manning n
    silt_factor: float | None = None       # Lacey silt factor
    bed_slope_1_in_n: float | None = None  # slope expressed as 1 in N

    # Geometry
    bridge_type: str = "submersible"       # "high_level" | "submersible"
    alignment: str = "square"             # "square" | "skew"
    skew_deg: float = 0.0                 # degrees
    n_spans: int = 12                     # SOM workbook default
    span_cc_m: float = 10.8              # m c/c — preliminary trial default
    deck_width_m: float = 8.4            # m — SOM workbook
    pier_width_m: float = 1.2            # m — SOM workbook
    deck_level_m: float | None = None    # metres RL
    deck_thickness_m: float = 0.75       # m
    wearing_coat_m: float = 0.075        # m — Assumed — requires engineering confirmation

    # Foundation
    sbc_kpa: float | None = None         # kPa (safe bearing capacity)
    foundation_type: str = "rock"        # "rock" | "soil"
    founding_level_m: float | None = None
    rock_embedment_m: float | None = None
    soil_angle_deg: float = 30.0         # Assumed — requires engineering confirmation

    # Materials
    concrete_grade_pier: str = "M25"
    concrete_grade_deck: str = "M25"
    steel_grade: str = "Fe415"
    unit_weight_concrete_kn_m3: float = 24.0  # kN/m³

    # Loads
    ll_class: str = "ClassAA_T"          # "ClassA" | "ClassAA_T" | "ClassAA_W" | "70R_W" | "70R_T"
    footpath_load_kpa: float = 0.0
    wearing_coat_density_kn_m3: float = 22.0  # kN/m³ — Assumed — requires engineering confirmation
    seismic_zone: int = 2                # IS 1893 zone (II–V)

    def validate(self) -> list[str]:
        """
        Check geometric and physical consistency.

        Returns input errors. Structural verification is a separate step.
        """
        errors = []
        for field in fields(self):
            value = getattr(self, field.name)
            types = get_args(field.type) or (field.type,)
            if field.type is int:
                valid = type(value) is int
            elif field.type is str:
                valid = isinstance(value, str)
            else:
                valid = (value is None and NoneType in types) or (
                    type(value) in (int, float) and abs(value) <= float_info.max)
            if not valid:
                errors.append(f"{field.name} has an invalid type or non-finite value.")
        if errors:
            return errors
        if self.schema_version != 1:
            errors.append("Unsupported bridge project schema version.")
        if self.n_spans < 1:
            errors.append("n_spans must be at least 1.")
        if self.span_cc_m <= 0:
            errors.append("span_cc_m must be positive.")
        if self.pier_width_m <= 0:
            errors.append("pier_width_m must be positive.")
        if self.span_cc_m <= self.pier_width_m:
            errors.append("span_cc_m must exceed pier_width_m.")
        if self.deck_width_m <= 0:
            errors.append("deck_width_m must be positive.")
        if self.deck_thickness_m <= 0:
            errors.append("deck_thickness_m must be positive.")
        if self.bridge_type == "high_level" and self.hfl_m is not None and self.deck_level_m is not None:
            if self.deck_level_m <= self.hfl_m:
                errors.append(
                    f"deck_level_m ({self.deck_level_m}) must be above hfl_m ({self.hfl_m})."
                )
        if self.hfl_m is not None and self.bed_level_m is not None:
            if self.bed_level_m >= self.hfl_m:
                errors.append(
                    f"bed_level_m ({self.bed_level_m}) must be below hfl_m ({self.hfl_m})."
                )
        if self.bridge_type not in ("high_level", "submersible"):
            errors.append("bridge_type must be 'high_level' or 'submersible'.")
        if self.alignment not in ("square", "skew"):
            errors.append("alignment must be 'square' or 'skew'.")
        if abs(self.skew_deg) >= 60:
            errors.append("skew_deg must be less than 60°.")
        elif ((self.alignment == "square" and self.skew_deg != 0) or
              (self.alignment == "skew" and self.skew_deg == 0)):
            errors.append("skew_deg must agree with the selected alignment.")
        if self.sbc_kpa is not None and self.sbc_kpa <= 0:
            errors.append("sbc_kpa must be positive.")
        for key in ("discharge_m3s", "roughness_n", "silt_factor", "bed_slope_1_in_n"):
            value = getattr(self, key)
            if value is not None and value <= 0:
                errors.append(f"{key} must be positive.")
        if self.rock_embedment_m is not None and self.rock_embedment_m < 0:
            errors.append("rock_embedment_m must be nonnegative.")
        if self.foundation_type not in ("rock", "soil"):
            errors.append("foundation_type must be 'rock' or 'soil'.")
        if self.unit_weight_concrete_kn_m3 <= 0:
            errors.append("unit_weight_concrete_kn_m3 must be positive.")
        if self.ll_class not in ("ClassA", "ClassAA_T", "ClassAA_W", "70R_W", "70R_T"):
            errors.append("ll_class must be one of ClassA, ClassAA_T, ClassAA_W, 70R_W, 70R_T.")
        if self.seismic_zone not in (2, 3, 4, 5):
            errors.append("seismic_zone must be 2, 3, 4 or 5 per IS 1893.")
        return errors

    def to_legacy_overrides(self) -> dict:
        """Map available fields to LegacyProject override cell addresses."""
        errors = self.validate()
        if errors:
            raise ValueError(" ".join(errors))
        if self.bridge_type != "submersible" or self.alignment != "square":
            raise ValueError("The SOM legacy override bindings apply to the square submersible case.")
        overrides = {}
        if self.hfl_m is not None:
            overrides[BINDINGS["hfl"]] = self.hfl_m
        if self.roughness_n is not None:
            overrides[BINDINGS["manning_n"]] = self.roughness_n
        if self.silt_factor is not None:
            overrides[BINDINGS["silt_factor"]] = self.silt_factor
        if self.sbc_kpa is not None:
            # The SOM worksheet converts E17 to kPa using G17 = E17 * 10.
            overrides[BINDINGS["sbc_t_m2"]] = self.sbc_kpa / 10
        if self.rock_embedment_m is not None:
            overrides[BINDINGS["rock_embedment"]] = self.rock_embedment_m
        return overrides

    def to_dict(self) -> dict:
        result = {}
        for f in fields(self):
            v = getattr(self, f.name)
            if v is not None:
                result[f.name] = v
        return result

    def save(self, path: str | _Path) -> None:
        """Save project as JSON."""
        _Path(path).write_text(
            _json.dumps(self.to_dict(), indent=2, ensure_ascii=False, allow_nan=False),
            encoding="utf-8",
        )

    @classmethod
    def load(cls, path: str | _Path) -> "BridgeProject":
        """Load project from JSON."""
        data = _json.loads(_Path(path).read_text(encoding="utf-8"))
        return cls(**{k: v for k, v in data.items() if k in {f.name for f in fields(cls)}})

    @classmethod
    def parse(cls, payload: dict) -> "BridgeProject":
        """Create a BridgeProject from a dict, ignoring unknown keys."""
        if not isinstance(payload, dict):
            raise ValueError("BridgeProject.parse expects a dict.")
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in payload.items() if k in known})
