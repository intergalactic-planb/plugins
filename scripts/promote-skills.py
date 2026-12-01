#!/usr/bin/env python3
"""Open product release PRs for one published staging release."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

STAGING = "intergalactic-planb/plugins"
PRODUCTS = ("quotcatapp/plugins", "getquotalogic/plugins")
MANIFESTS = (".claude-plugin/plugin.json", ".codex-plugin/plugin.json")
MARKER = ".github/staging-release"
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def run(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, text=True).strip()


def version(root):
    values = [json.loads((root / p).read_text())["version"] for p in MANIFESTS]
    if values[0] != values[1] or not VERSION.fullmatch(values[0]):
        raise ValueError(f"{root}: plugin manifest versions must match")
    return values[0]


def validate_skills(root):
    if not any(root.glob("*/SKILL.md")):
        raise ValueError("Staging release has no skills")
    excluded = re.compile(r"quotcat|quotalogic|yandex|\balice\b|[\u0400-\u04ff]", re.I)
    for p in root.rglob("*"):
        if p.is_symlink() or excluded.search(p.relative_to(root).as_posix()):
            raise ValueError(f"Unexpected entry in shared skills: {p}")
        if p.is_file() and p.suffix.lower() == ".md" and excluded.search(p.read_text()):
            raise ValueError(f"Expected brand-neutral English skill: {p}")


def prepare(repo, directory, source, tag, sha):
    checkout = directory / repo.split("/")[0]
    run("gh", "repo", "clone", repo, str(checkout), "--", "--branch", "main")
    marker = checkout / MARKER
    stamp = f"{tag} {sha}"
    current = version(checkout)
    new_version = tag[1:]
    if tuple(map(int, current.split("."))) > tuple(map(int, new_version.split("."))):
        raise ValueError(f"{repo}: {tag} is older than product version {current}")
    if marker.is_file():
        previous_tag, previous_sha = marker.read_text().split()
        if previous_tag == tag and previous_sha == sha and current == new_version:
            print(f"{repo}: already promoted {tag}")
            return
        if not VERSION.fullmatch(previous_tag.removeprefix("v")) or (
            tuple(map(int, previous_tag[1:].split("."))) >= tuple(map(int, tag[1:].split(".")))
        ):
            raise ValueError(f"{repo}: cannot promote {tag} over {previous_tag}")

    if current == new_version:
        if run("git", "rev-parse", "HEAD:skills", cwd=checkout) != run(
            "git", "rev-parse", "HEAD:skills", cwd=source
        ):
            raise ValueError(f"{repo}: different skills already use {tag}; publish a newer staging release")
        print(f"{repo}: already at {tag} with matching skills")
        return

    branch = f"promote/staging-{tag}"
    remote_ref = f"refs/remotes/origin/{branch}"
    if run("git", "for-each-ref", "--format=%(refname)", remote_ref, cwd=checkout):
        # A previous invocation may have pushed the branch before creating its PR.
        if run("git", "show", f"{remote_ref}:{MARKER}", cwd=checkout) != stamp:
            raise ValueError(f"{repo}: existing branch has a different staging revision")
        for manifest in MANIFESTS:
            branch_manifest = json.loads(run("git", "show", f"{remote_ref}:{manifest}", cwd=checkout))
            if branch_manifest["version"] != new_version:
                raise ValueError(f"{repo}: existing {branch} must be updated to version {new_version}")
        return repo, checkout, branch, False

    run("git", "switch", "-c", branch, cwd=checkout)
    shutil.rmtree(checkout / "skills")
    shutil.copytree(source / "skills", checkout / "skills")
    for p in MANIFESTS:
        file = checkout / p
        data = json.loads(file.read_text())
        data["version"] = new_version
        file.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    marker.write_text(stamp + "\n")
    if repo == PRODUCTS[0]:
        run(sys.executable, "scripts/build-alice-archives.py", cwd=checkout)
    run("git", "add", "-A", cwd=checkout)
    run("git", "diff", "--cached", "--check", cwd=checkout)
    run("git", "commit", "-m", f"promote shared skills from staging {tag}", cwd=checkout)
    return repo, checkout, branch, True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag", help="published staging tag, e.g. v0.5.79")
    tag = parser.parse_args().tag
    if not tag.startswith("v") or not VERSION.fullmatch(tag[1:]):
        parser.error("expected vMAJOR.MINOR.PATCH")
    release = json.loads(run("gh", "release", "view", tag, "--repo", STAGING,
                             "--json", "tagName,isDraft"))
    if release["isDraft"] or release["tagName"] != tag:
        raise ValueError("Select a published staging release")
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp)
        source = directory / "staging"
        run("gh", "repo", "clone", STAGING, str(source), "--", "--branch", tag, "--depth", "1")
        sha = run("git", "rev-parse", f"refs/tags/{tag}^{{commit}}", cwd=source)
        if run("git", "rev-parse", "HEAD", cwd=source) != sha or version(source) != tag[1:]:
            raise ValueError("Staging tag, checkout and manifests must agree")
        validate_skills(source / "skills")
        prepared = [prepare(repo, directory, source, tag, sha) for repo in PRODUCTS]
        for item in filter(None, prepared):
            repo, checkout, branch, push = item
            if push:
                run("git", "push", "origin", branch, cwd=checkout)
            existing = run("gh", "pr", "list", "--repo", repo, "--base", "main",
                           "--head", branch, "--json", "url", "--jq", ".[0].url // empty")
            print(existing or run("gh", "pr", "create", "--repo", repo, "--base", "main",
                                  "--head", branch, "--title", f"Promote staging skills {tag}",
                                  "--body", f"Publish shared skills from {STAGING}@{sha} ({tag})."))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
