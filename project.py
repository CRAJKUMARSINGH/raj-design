"""Versioned inputs for the legacy design replay."""

from dataclasses import asdict, dataclass, fields
import math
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
