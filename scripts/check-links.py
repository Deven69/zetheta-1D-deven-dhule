#!/usr/bin/env python3
"""Check local Markdown links and repository paths referenced in Markdown."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
LINK_PATTERN = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
PATH_PATTERN = re.compile(
    r"(?<![\w.-])(?:\.zetheta-project\.json|README\.md|SUBMISSION\.md|"
    r"(?:docs|k8s|helm|scripts|Dockerfiles)/[A-Za-z0-9_.-]+"
    r"(?:/[A-Za-z0-9_.-]+)*)"
)


def local_link_target(markdown_file: Path, raw_target: str) -> Path | None:
    target = raw_target.strip().split()[0].strip("<>")
    parsed = urlparse(target)
    if parsed.scheme or target.startswith("//"):
        return None
    path = unquote(parsed.path)
    if not path:
        return None
    return (markdown_file.parent / path).resolve()


def main() -> int:
    errors: list[str] = []
    checked: set[tuple[Path, str]] = set()

    for markdown_file in ROOT.rglob("*.md"):
        if ".git" in markdown_file.parts:
            continue
        text = markdown_file.read_text(encoding="utf-8")

        for match in LINK_PATTERN.finditer(text):
            target = local_link_target(markdown_file, match.group(1))
            if target is None:
                continue
            checked.add((markdown_file, match.group(1)))
            if not target.exists():
                errors.append(
                    f"{markdown_file.relative_to(ROOT)}: missing link target "
                    f"{match.group(1)}"
                )

        for match in PATH_PATTERN.finditer(text):
            relative = match.group(0)
            target = (ROOT / relative).resolve()
            checked.add((markdown_file, relative))
            if not target.exists():
                errors.append(
                    f"{markdown_file.relative_to(ROOT)}: missing referenced "
                    f"path {relative}"
                )

    if errors:
        print("\n".join(sorted(set(errors))), file=sys.stderr)
        return 1

    print(f"Checked {len(checked)} local Markdown references; no missing targets.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
