"""Guard: keep the repository free of narrative markdown that nothing consumes.

Every agent session has added a summary markdown with no link to the code. This
test fails when a markdown file appears outside the explicit allowlist, so a new
document must either be wired into code, tests or a served route, or be added to
ALLOWED with a stated reason.
"""

import os
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parent

# Markdown referenced by code, tests, served routes, packaging or the standing
# orders. Everything else is narrative and must not be committed.
ALLOWED = {
    "AGENTS.md",                       # workspace rules
    "ARCHIVE-INCORPORATION.md",        # approval register and remaining work linked from STATUS.md
    "CASEBOOK.md",                     # packaged by package_review.py
    "CODE-JUNCTION/README.md",         # keeps the reserved folder in git
    "DESIGN-DECISIONS.md",             # referenced by integration.py
    "DESIGN-OPTIONS.md",               # packaged by package_review.py
    "PROJECT OBJECTIVE.MD",            # packaged by package_review.py
    "README.md",                       # read by deploy/test_publish.py
    "REVIEW-GATE.md",                  # served at /review-gate, asserted in tests
    "STATUS.md",                       # read by deploy/test_publish.py
}

# Private records from the archive review can be present in a working checkout.
LOCAL_ARCHIVE_RECORDS = {
    "CODE-JUNCTION/patch.md",          # incoming archive review brief
    "PHASE_1_INVENTORY_REPORT.md",      # private archive inventory
    "PHASE_2_SHEET_NAMES.md",           # private worksheet classification
}

SKIP_DIRS = {".venv", ".git", ".kiro", "node_modules", "output", "outputs",
             "wheelhouse", "history", "handoff"}


def present_markdown():
    found = set()
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [name for name in dirs if name not in SKIP_DIRS
                   and not (Path(base, name) / "pyvenv.cfg").is_file()]
        for name in files:
            if name.lower().endswith(".md"):
                found.add(Path(base, name).relative_to(ROOT).as_posix())
    return found


class TestMarkdownPolicy(unittest.TestCase):
    def test_only_allowlisted_markdown_is_present(self):
        extra = sorted(present_markdown() - ALLOWED - LOCAL_ARCHIVE_RECORDS)
        self.assertEqual(
            extra, [],
            "Non-functional markdown must not be added. Wire the content into "
            "code/tests/routes, or extend ALLOWED with a justification:\n"
            + "\n".join(extra),
        )

    def test_allowlisted_markdown_exists(self):
        missing = sorted(ALLOWED - present_markdown())
        self.assertEqual(missing, [], f"Allowlisted markdown is missing: {missing}")


if __name__ == "__main__":
    unittest.main()
