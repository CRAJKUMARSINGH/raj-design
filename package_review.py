"""Package the tracked review build, pinned wheels and verified sample outputs."""

from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile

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
    tracked = {ROOT / name for name in files if name}
    samples = {file for name in SAMPLE_RUNS for file in (OUTPUT / "verified" / name).glob("*")
               if file.is_file()}
    inventory = {file for file in (OUTPUT / "source-inventory").glob("*") if file.is_file()}
    path = OUTPUT / "RAJ-DESIGN-Windows-Review.zip"
    with ZipFile(path, "w", compression=ZIP_DEFLATED, compresslevel=1) as archive:
        for file in sorted(tracked | samples | wheels | inventory):
            archive.write(file, Path("RAJ-DESIGN") / file.relative_to(ROOT))
    with ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError("Review archive integrity check failed.")
    print(path)


if __name__ == "__main__":
    build_package()
