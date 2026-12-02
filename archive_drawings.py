"""Publish preserved SOM archive drawings with their project-specific provenance."""

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import RectangleObject


ARCHIVE = Path(__file__).resolve().parent / "sources" / "legacy"


@dataclass(frozen=True)
class ArchiveDrawing:
    section: int
    filename: str
    title: str
    notes: tuple[str, ...]
    crop: tuple[float, float, float, float]
    rotate_left: bool = False
    reference_page: int | None = None


# Trim only the blank border of each reviewed A4 source, in top-left fractions.
SOM_DRAWINGS = (
    ArchiveDrawing(9, "SOM archive river longitudinal section.pdf", "River longitudinal section", (
        "Kherwara SOM survey print. Matches the vector profile on physical page 43 of Untitled.pdf.",
        "The title ends at chainage 210. The plotted table extends to 235.",
    ), (.031, .047, .969, .952), reference_page=43),
    ArchiveDrawing(9, "SOM archive road longitudinal section.pdf", "Road longitudinal section", (
        "Kherwara SOM survey print. Matches the vector profile on physical page 53 of Untitled.pdf.",
        "The title ends at chainage 180. The plotted table extends to 190.",
    ), (.031, .047, .969, .952), reference_page=53),
    ArchiveDrawing(11, "SOM archive GAD CAD plot.pdf", "Archived CAD arrangement plot", (
        "Both deck labels show RL 101.600 m. The plot shows HFL 100.600 m and 8.8 m bays.",
        "These values agree with the archived workbook. The alternate arrangement print carries a conflicting label.",
    ), (.146, .032, .855, .996), True),
    ArchiveDrawing(11, "SOM archive GAD.pdf", "Alternate archived arrangement print", (
        "The same elevation carries deck labels RL 104.430 m and RL 101.600 m.",
        "The workbook and the archived CAD plot agree on RL 101.600 m. Approval of the drawing revision remains open.",
    ), (.034, .323, .991, .677)),
    ArchiveDrawing(12, "SOM archive pier section.pdf", "Archived pier section and foundation plan", (
        "The drawing shows 12.0 m by 3.8 m footing plan dimensions.",
        "Both dimensions agree with the pier stability worksheet D53 and F53. Reinforcement and field applicability require review.",
    ), (.010, .337, .990, .664)),
    ArchiveDrawing(16, "SOM archive slab anchorage detail.pdf", "Archived slab anchorage detail", (
        "The detail shows 32 mm anchorage bars at 1,500 mm centres.",
        "The nominal diameter agrees with Deck Anchorage C31. Effective steel area and loaded width require review.",
    ), (.145, .006, .849, .994), True),
    ArchiveDrawing(17, "SOM archive abutment sections.pdf", "Archived abutment sections", (
        "The footing dimension chain totals 8,050 mm, agreeing with the workbook drawing at M33.",
        "The 8,350 mm label spans the separate 300 mm deep lower layer. The transverse section shows 8,400 mm deck width.",
    ), (.010, .317, .990, .682)),
    ArchiveDrawing(17, "SOM archive abutment reinforcement.pdf", "Archived abutment reinforcement", (
        "The sketch records bar callouts and a variable abutment stem height.",
        "Reinforcement and detailing require engineering review for the applicable foundation and load cases.",
    ), (.010, .282, .990, .719)),
)


def available_drawings():
    return tuple(drawing for drawing in SOM_DRAWINGS if (ARCHIVE / drawing.filename).is_file())


def merge_archive_drawings(report, destination, placements):
    """Fit vector drawings into the report frames and attach the exact originals."""
    writer = PdfWriter(clone_from=report)
    for index, drawing, frame in placements:
        original = (ARCHIVE / drawing.filename).read_bytes()
        reader = PdfReader(BytesIO(original))
        if len(reader.pages) != 1:
            raise ValueError(f"Expected a single drawing sheet in {drawing.filename}")
        page = reader.pages[0]
        if page.rotation:
            page.transfer_rotation_to_content()
        media = page.mediabox
        w, h = float(media.width), float(media.height)
        crop_left, crop_top, crop_right, crop_bottom = drawing.crop
        left = float(media.left) + crop_left * w
        bottom = float(media.top) - crop_bottom * h
        width = (crop_right - crop_left) * w
        height = (crop_bottom - crop_top) * h
        page.cropbox = RectangleObject((left, bottom, left + width, bottom + height))
        transform = Transformation().translate(-left, -bottom)
        if drawing.rotate_left:
            transform = transform.rotate(90).translate(height, 0)
            width, height = height, width
        x, y, frame_width, frame_height = frame
        scale = min(frame_width / width, frame_height / height)
        transform = transform.scale(scale, scale).translate(
            x + (frame_width - width * scale) / 2, y + (frame_height - height * scale) / 2
        )
        writer.pages[index].merge_transformed_page(page, transform)
        writer.add_attachment(drawing.filename, original)
    with Path(destination).open("wb") as stream:
        writer.write(stream)
