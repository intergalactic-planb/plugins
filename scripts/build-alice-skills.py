"""Build the versioned Quotalogic skills ZIP for Alice."""

import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_NAME = re.compile(r"quotalogic-yandex-skills-[0-9]+\.[0-9]+\.[0-9]+\.zip")
ARCHIVE_LINK = re.compile(r"\]\(\.\./\.\./\.\./yandex/[^/)\s]+\.zip\)")
SKILL_HEADER = """---
name: quotalogic
description: Use for Quotalogic catalog imports from supplier files or links, manual catalog and product changes, currency conversion and exchange rates, and creating, editing or publishing quotes and proposals.
---

# Quotalogic

Use the connected Quotalogic plugin. If it is unavailable, ask the user to connect it in Plugins. Choose the workflow that matches the task before calling tools. Follow its confirmations, checks and stop conditions. If the task spans several workflows, apply each only to its corresponding part.
"""


def skill_files():
    files = {}
    sections = []
    routes = {}
    for manifest in sorted((ROOT / "skills").glob("*/SKILL.md")):
        folder = manifest.parent
        if folder.is_symlink() or manifest.is_symlink():
            raise SystemExit(f"Skill files must not be symlinks: {manifest}")
        source = manifest.read_text(encoding="utf-8")
        _, separator, body = source.partition("\n---\n")
        body = body.strip()
        if not source.startswith("---\n") or not separator or not body.startswith("# "):
            raise SystemExit(f"Expected frontmatter followed by a heading in {manifest}")
        title = body.splitlines()[0][2:]
        anchor = re.sub(r"[^a-z0-9 -]", "", title.lower()).replace(" ", "-")
        if not anchor or anchor in routes:
            raise SystemExit(f"Skill heading must have a unique anchor: {title}")
        routes[anchor] = title
        reference_prefix = f"references/{folder.name}/"
        section = re.sub(r"^(#{1,5}) ", r"\1# ", body, flags=re.MULTILINE)
        sections.append(section.replace("references/", reference_prefix))

        references = folder / "references"
        if references.is_symlink():
            raise SystemExit(f"Unsupported reference path: {references}")
        for reference in sorted(references.rglob("*")):
            relative = reference.relative_to(references)
            if any(part.startswith(".") for part in relative.parts):
                continue
            if reference.is_symlink() or "\\" in relative.as_posix():
                raise SystemExit(f"Unsupported reference path: {reference}")
            if reference.is_file():
                entry = f"quotalogic/{reference_prefix}{relative.as_posix()}"
                data = reference.read_bytes()
                if reference.suffix == ".md":
                    data = data.replace(b"references/", reference_prefix.encode())
                files[entry] = data

    if not sections:
        raise SystemExit("No skills found")
    links = "\n".join(f"- [{title}](#{anchor})" for anchor, title in routes.items())
    sections = [SKILL_HEADER.rstrip(), links, *sections]
    files["quotalogic/SKILL.md"] = ("\n\n".join(sections) + "\n").encode()
    return files


def build():
    versions = [
        json.loads((ROOT / directory / "plugin.json").read_text(encoding="utf-8"))["version"]
        for directory in (".codex-plugin", ".claude-plugin")
    ]
    filename = f"quotalogic-yandex-skills-{versions[0]}.zip"
    if versions[0] != versions[1] or not ARCHIVE_NAME.fullmatch(filename):
        raise SystemExit("Plugin manifests must have the same numeric patch version")

    guides = {}
    for locale in ("en", "ru"):
        guide = ROOT / "docs" / "connect" / locale / "alice-act.md"
        original = guide.read_text(encoding="utf-8")
        updated, matches = ARCHIVE_LINK.subn(f"](../../../yandex/{filename})", original)
        if matches != 1:
            raise SystemExit(f"Expected one Alice skills archive link in {guide}")
        if updated != original:
            guides[guide] = updated

    files = skill_files()
    directory = ROOT / "yandex"
    directory.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=directory) as temporary:
        archive_path = Path(temporary) / filename
        with ZipFile(archive_path, "w") as archive:
            # Fixed timestamps and stored entries keep the ZIP identical on macOS and Linux.
            for name, data in sorted(files.items()):
                entry = ZipInfo(name)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, data)
        archive_path.replace(directory / filename)

    for guide, updated in guides.items():
        guide.write_text(updated, encoding="utf-8")
    for existing in directory.glob("quotalogic-yandex-skills-*.zip"):
        if existing.name != filename and ARCHIVE_NAME.fullmatch(existing.name):
            existing.unlink()
    print(f"yandex/{filename}")


if __name__ == "__main__":
    build()
