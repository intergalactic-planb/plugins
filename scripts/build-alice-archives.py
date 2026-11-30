"""Build the versioned Quotalogic ZIPs for Alice."""

import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ("skills", "cloud")
ARCHIVE_PREFIX = "quotalogic-yandex"
ARCHIVE_NAME = re.compile(rf"{ARCHIVE_PREFIX}-(?:skills|cloud)-[0-9]+\.[0-9]+\.[0-9]+\.zip")
ARCHIVE_LINK = re.compile(rf"\]\([^()\s]+/{ARCHIVE_PREFIX}-(skills|cloud)-[^/)\s]+\.zip\)")
DOWNLOAD_BASE = "https://raw.githubusercontent.com/intergalactic-planb/plugins/refs/heads/main/yandex"
SKILL_HEADER = """---
name: quotalogic
description: Use for Quotalogic catalog imports from supplier files or links, manual catalog and product changes, currency conversion and exchange rates, and creating, editing or publishing quotes and proposals.
---

# Quotalogic

Use the connected Quotalogic plugin. If it is unavailable, ask the user to connect it in Plugins. Choose the workflow that matches the task before calling tools. Follow its confirmations, checks and stop conditions. If the task spans several workflows, apply each only to its corresponding part.
"""


def skill_files():
    files = {}
    originals = {}
    sections = []
    routes = {}
    for manifest in sorted((ROOT / "skills").glob("*/SKILL.md")):
        folder = manifest.parent
        if folder.is_symlink() or manifest.is_symlink():
            raise SystemExit(f"Skill files must not be symlinks: {manifest}")
        original = manifest.read_bytes()
        originals[manifest.relative_to(ROOT).as_posix()] = original
        source = original.decode("utf-8")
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
                originals[reference.relative_to(ROOT).as_posix()] = data
                if reference.suffix == ".md":
                    data = data.replace(b"references/", reference_prefix.encode())
                files[entry] = data

    if not sections:
        raise SystemExit("No skills found")
    links = "\n".join(f"- [{title}](#{anchor})" for anchor, title in routes.items())
    sections = [SKILL_HEADER.rstrip(), links, *sections]
    files["quotalogic/SKILL.md"] = ("\n\n".join(sections) + "\n").encode()
    return files, originals


def cloud_files(manifest, skills):
    icon = "assets/quotalogic-icon.png"
    manifest.pop("skills", None)
    manifest["interface"].update(
        displayName="Quotalogic Staging",
        logo=icon,
        composerIcon=icon,
    )
    connector = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]["quotalogic"]
    mcp = {"mcpServers": {"quotalogic": {"type": connector["type"], "url": connector["url"]}}}
    return {
        **skills,
        ".codex-plugin/plugin.json": (json.dumps(manifest, indent=2) + "\n").encode(),
        ".mcp.json": (json.dumps(mcp, indent=2) + "\n").encode(),
        icon: (ROOT / "yandex" / icon).read_bytes(),
    }


def build():
    codex, claude = (
        json.loads((ROOT / directory / "plugin.json").read_text(encoding="utf-8"))
        for directory in (".codex-plugin", ".claude-plugin")
    )
    filenames = {package: f"{ARCHIVE_PREFIX}-{package}-{codex['version']}.zip" for package in PACKAGES}
    if codex["version"] != claude["version"] or not all(ARCHIVE_NAME.fullmatch(name) for name in filenames.values()):
        raise SystemExit("Plugin manifests must have the same numeric patch version")

    pages = [ROOT / "docs" / "connect" / locale / "alice-act.md" for locale in ("en", "ru")]
    pages.append(ROOT / "yandex" / "README.md")
    updates = {}
    for page in pages:
        original = page.read_text(encoding="utf-8")
        if sorted(ARCHIVE_LINK.findall(original)) != sorted(PACKAGES):
            raise SystemExit(f"Expected one link to each Alice archive in {page}")
        updated = ARCHIVE_LINK.sub(lambda link: f"]({DOWNLOAD_BASE}/{filenames[link[1]]})", original)
        if updated != original:
            updates[page] = updated

    bundled_skills, original_skills = skill_files()
    packages = {"skills": bundled_skills, "cloud": cloud_files(codex, original_skills)}
    directory = ROOT / "yandex"
    directory.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=directory) as temporary:
        for package, files in packages.items():
            with ZipFile(Path(temporary) / filenames[package], "w") as archive:
                # Fixed timestamps and stored entries keep the ZIP identical on macOS and Linux.
                for name, data in sorted(files.items()):
                    entry = ZipInfo(name)
                    entry.create_system = 3
                    entry.external_attr = 0o100644 << 16
                    archive.writestr(entry, data)
        for filename in filenames.values():
            (Path(temporary) / filename).replace(directory / filename)

    for page, updated in updates.items():
        page.write_text(updated, encoding="utf-8")
    for existing in directory.glob(f"{ARCHIVE_PREFIX}-*.zip"):
        if existing.name not in filenames.values() and ARCHIVE_NAME.fullmatch(existing.name):
            existing.unlink()
    for filename in filenames.values():
        print(f"yandex/{filename}")


if __name__ == "__main__":
    build()
