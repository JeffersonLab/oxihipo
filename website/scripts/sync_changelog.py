"""Generate docs/docs/release-notes.md from the repo's CHANGELOG.md.

The changelog is the single source of truth. Run this before `zensical build`
or `zensical serve`; the generated page is gitignored. The version badge is
static on purpose (see RELEASING.md) and read from py/pyproject.toml.
"""

import re
from pathlib import Path

from lists import separate_lists

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
TARGET = HERE.parent / "docs" / "docs" / "release-notes.md"

PAGE = """---
title: Release notes
description: Version history for oxihipo, generated from CHANGELOG.md.
---

<!-- GENERATED FILE, do not edit. Source: CHANGELOG.md, via website/scripts/sync_changelog.py -->

# Release notes

[![PyPI](https://img.shields.io/badge/pypi-v{version}-006dad)](https://pypi.org/project/oxihipo/)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776ab)](https://pypi.org/project/oxihipo/)

`pip install oxihipo` gets **{version}**, the newest release below. Every
version is also a
[GitHub release](https://github.com/mathieuouillon/oxihipo/releases).

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
the project follows [SemVer](https://semver.org/spec/v2.0.0.html) — while the
version is below `1.0.0`, **minor releases may contain breaking changes**.

"""


def number_repeats(text: str) -> str:
    """Give repeated headings the anchors GitHub would: added, added-1, ..."""
    seen: dict[str, int] = {}

    def anchor(match: re.Match[str]) -> str:
        slug = match[1].lower()
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        return f"{match[0]} {{#{slug}-{count}}}" if count else match[0]

    return re.sub(r"^### (\w+)$", anchor, text, flags=re.M)


def main() -> None:
    manifest = (ROOT / "py" / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version = "([^"]+)"', manifest, re.M)
    if not match:
        raise SystemExit("could not read the version from py/pyproject.toml")
    version = match[1]

    body = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    body = re.sub(r"^#\s+Changelog\s*\n+", "", body)
    body = re.sub(r"^All notable changes[\s\S]*?breaking changes\.\s*\n+", "", body)

    TARGET.write_text(PAGE.format(version=version) + number_repeats(separate_lists(body)), encoding="utf-8")
    print(f"sync_changelog: wrote {TARGET.name} for {version}")


if __name__ == "__main__":
    main()
