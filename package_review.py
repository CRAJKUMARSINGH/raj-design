"""Package the review source, pinned wheels and verified sample outputs."""

from pathlib import Path
import hashlib
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile

from bedach_seed import SEED_CASES, bedach_seed_bytes
from verify_artifacts import verify


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"
SAMPLE_RUNS = ("som", "som-hfl", "som-foundation", "som-hydraulic-inputs", "sirval", "skew25",
               "bedach-high", "bedach-submersible", "takeoff-demo")


def build_package():
    verify(OUTPUT / "verified")
    wheels = set((ROOT / "wheelhouse").glob("*.whl"))
    lock = (ROOT / "requirements-win-py312.lock").read_text(encoding="utf-8").splitlines()
    needed = [item.lower().replace("-", "_").replace("==", "-") + "-" for item in lock if item]
    if any(not any(wheel.name.lower().startswith(prefix) for wheel in wheels) for prefix in needed):
        raise SystemExit("Download the pinned Windows Python 3.12 wheels into wheelhouse first.")
    files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode("utf-8").split("\0")
    tracked = {ROOT / name for name in files if name and (ROOT / name).is_file()}
    root_code = {path for path in ROOT.glob("*.py") if path.is_file()}
    documentation = {ROOT / "CASEBOOK.md", ROOT / "DESIGN-OPTIONS.md", ROOT / "PROJECT OBJECTIVE.MD"}
    sample_folders = [*(OUTPUT / "verified" / name for name in SAMPLE_RUNS),
                      OUTPUT / "som-hfl-options-reviewed", OUTPUT / "bedach-issue"]
    samples = {file for folder in sample_folders for file in folder.rglob("*")
               if file.is_file()}
    sample_inputs = set((ROOT / "samples").rglob("*.json")) | set(
        (ROOT / "samples" / "som-hfl-options").glob("*.txt"))
    inventory = {file for file in (OUTPUT / "source-inventory").glob("*") if file.is_file()}
    code_junction = {
        file for file in (ROOT / "CODE-JUNCTION").iterdir()
        if file.is_file() and file.suffix.lower() in {".xls", ".xlsx", ".pdf", ".txt"}
        and not file.name.startswith("~$")
    }
    source_checks = {
        file for folder in (
            OUTPUT / "verified" / "code-junction",
            OUTPUT / "verified" / "bridge-archive",
        )
        for file in folder.rglob("*")
        if file.is_file() and file.suffix.lower() in {".json", ".png", ".log"}
    }
    path = OUTPUT / "RAJ-DESIGN-Windows-Review.zip"
    candidate = path.with_suffix(".zip.tmp")
    with ZipFile(candidate, "w", compression=ZIP_DEFLATED, compresslevel=1) as archive:
        for file in sorted(tracked | root_code | documentation | sample_inputs | samples | wheels | inventory
                           | code_junction | source_checks):
            archive.write(file, Path("RAJ-DESIGN") / file.relative_to(ROOT))
        for case in SEED_CASES:
            archive.writestr(f"RAJ-DESIGN/samples/{case}-intake.xlsx", bedach_seed_bytes(case))
    with ZipFile(candidate) as archive:
        if archive.testzip() is not None:
            raise ValueError("Review archive integrity check failed.")
        names = archive.namelist()
        assert not any(Path(name).name.startswith("~$") for name in names)
        for line in (ROOT / "SOURCE-SHA256.txt").read_text(encoding="utf-8").splitlines():
            expected, relative = line.split(maxsplit=1)
            member = (Path("RAJ-DESIGN") / relative).as_posix()
            assert member in names, relative
            assert hashlib.sha256(archive.read(member)).hexdigest() == expected, relative
    candidate.replace(path)
    print(path)


if __name__ == "__main__":
    build_package()
