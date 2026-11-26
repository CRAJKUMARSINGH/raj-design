"""Run the SOM baseline using the normal integration workflow."""

from pathlib import Path

from integration import audit


if __name__ == "__main__":
    audit(Path(__file__).resolve().parent / "output" / "verified" / "som", {"case": "som"})
